# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization: shared optimizer (loaded with %run by 03_02 and 04_02)
# MAGIC
# MAGIC Same optimizer as 3.0 `03_02` / `04_02` (the class and the three functions were copied unchanged in logic; docstrings shortened). It picks one call scenario per HCP to maximise total predicted NBRx, within a total call budget and a per-territory call limit, solving territory groups one bucket at a time (GLPK_MI).

# COMMAND ----------

# DBTITLE 1,Imports
import json, operator, logging, datetime
from typing import Any, Dict, Union, AnyStr, Mapping, Optional, SupportsFloat
import cvxpy as cp
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

# COMMAND ----------

# DBTITLE 1,CVXPYBooleanInterface (unchanged from 3.0)
class CVXPYBooleanInterface:
    def __init__(self, program_table: pd.DataFrame, program_dict: Dict):
        """Boolean assignment problem: one selection variable per row of program_table."""
        self.objective_terms = []
        self.constraints = []
        self._problem = None
        self._objective = None
        self._program_table = program_table
        self._program_dict = program_dict
        self.additional_variables = {}
        self.element_selection_variable = cp.Variable((program_table.shape[0], 1), boolean=True)
        self._parameterized_variables = (
            {param_name: cp.Parameter((program_table.shape[0], 1), name=param_name)
             for param_name in program_dict["parameterized_variables"]}
            if "parameterized_variables" in program_dict else {})
        self._minimize = program_dict["minimize"]
        func_mapper = {
            "element_level_objective_terms": self.add_linear_element_level_objective_term,
            "group_objective_terms": self.add_group_objective_term,
            "element_constraints": self.add_element_constraint,
            "group_constraints": self.add_group_constraint,
            "global_constraints": self.add_global_constraint,
        }
        for term_type in set(program_dict.keys()) & set(func_mapper.keys()):
            for term in program_dict[term_type]:
                func_mapper[term_type](**program_dict[term_type][term])

    @property
    def program_table(self):
        return self._program_table

    @property
    def program_dict(self):
        return self._program_dict

    @property
    def objective(self):
        if self._minimize:
            self._objective = cp.Minimize(cp.sum(self.objective_terms))
        else:
            self._objective = cp.Maximize(cp.sum(self.objective_terms))
        return self._objective

    @property
    def problem(self):
        if not self._problem:
            self._problem = cp.Problem(self.objective, self.constraints)
        return self._problem

    @property
    def status(self):
        return self._problem.status if self._problem else self.problem.status

    @staticmethod
    def _validate_comparison(comparison: str, raise_exc: Optional[bool] = True):
        valid = comparison in ["le", "ge", "eq"]
        if not valid:
            warning = f"Comparison provided {comparison} is not valid. Please use one of 'le', 'ge', 'eq'"
            if not raise_exc:
                logging.warning(warning)
            else:
                raise ValueError(warning)

    @staticmethod
    def _validate_numeric_vector(vector: np.ndarray, name: str, raise_exc: Optional[bool] = True):
        numeric_kinds = set("buifc")
        valid = (vector.dtype.kind in numeric_kinds) and (np.sum(np.isnan(vector)) == 0)
        if not valid:
            warning = f"Vector {name} is not numeric or contains nans"
            if not raise_exc:
                logging.warning(warning)
            else:
                raise ValueError(warning)

    def solve(self, param_feed_dict: Optional[Mapping[str, np.ndarray]] = None,
              backend_solver: Optional[str] = cp.GLPK_MI, **kwargs) -> Dict:
        if param_feed_dict:
            missing_items = set(self._parameterized_variables.keys()) - set(param_feed_dict.keys())
            if len(missing_items) > 0:
                raise ValueError(f"Please ensure you provide a value for each parameterized variable. Missing {missing_items}")
            for param in param_feed_dict:
                self._parameterized_variables[param].value = param_feed_dict[param]
        self.problem.solve(solver=backend_solver, **kwargs)
        return self.report_results()

    def report_results(self) -> Dict:
        elements = {"element_selection_variable": self.element_selection_variable.value}
        if len(self.additional_variables) > 0:
            other_vars = {key: self.additional_variables[key]["var"].value for key in self.additional_variables}
        else:
            other_vars = {}
        status = {"result_value": self._problem.value, "status": self.status}
        return {**elements, **other_vars, **status}

    def _get_field_or_numeric_value(self, coefficient: Union[str, SupportsFloat]):
        if coefficient in self._parameterized_variables:
            coefficient_vector = self._parameterized_variables[coefficient]
        elif isinstance(coefficient, str):
            coefficient_vector = np.expand_dims(self._program_table[coefficient].values, -1)
            self._validate_numeric_vector(coefficient_vector, coefficient)
        else:
            coefficient_vector = np.ones(self.element_selection_variable.shape) * coefficient
        return coefficient_vector

    def add_linear_element_level_objective_term(self, coefficient: Union[str, float], weight: Optional[SupportsFloat] = 1):
        coefficient = self._get_field_or_numeric_value(coefficient)
        self.objective_terms.append(cp.multiply(coefficient.T @ self.element_selection_variable, weight))

    def _add_group_selection_variable(self, group_column: str):
        unique_grouping_values = self._program_table[group_column].unique()
        group_var = cp.Variable(unique_grouping_values.shape, boolean=True)
        for idx, group_val in enumerate(unique_grouping_values):
            element_var_in_group = self.element_selection_variable[self._program_table[group_column] == group_val]
            self.constraints.append(element_var_in_group <= group_var[idx])
        self.additional_variables[group_column] = {"var": group_var, "group_col": group_column,
                                                   "grouping_value": unique_grouping_values}

    def add_group_objective_term(self, group_column: str, group_coefficients: Dict):
        if group_column not in self.additional_variables.keys():
            self._add_group_selection_variable(group_column)
        group_var_df = self.additional_variables[group_column]
        for idx, grouping_value in enumerate(group_var_df["grouping_value"]):
            coefficient = group_coefficients.get(grouping_value, group_coefficients["default"])
            self.objective_terms.append(coefficient * group_var_df["var"][idx])

    def add_element_constraint(self, coefficient: Union[AnyStr, SupportsFloat], comparison: str,
                               value: Union[AnyStr, SupportsFloat]):
        coefficient = self._get_field_or_numeric_value(coefficient)
        value = self._get_field_or_numeric_value(value)
        self._validate_comparison(comparison)
        comparison_operator = getattr(operator, comparison)
        self.constraints.append(comparison_operator(cp.multiply(coefficient, self.element_selection_variable), value))

    def add_group_constraint(self, group_column: str, coefficient: Union[AnyStr, SupportsFloat], comparison: str,
                             group_constraint_values: Dict):
        comparison_operator = getattr(operator, comparison)
        coefficient_vector = self._get_field_or_numeric_value(coefficient)
        for group_value, group_dataframe in self._program_table.groupby(group_column):
            index = (self._program_table[group_column] == group_value).values
            element_vars_in_group = self.element_selection_variable[index]
            group_coefficient_vector = coefficient_vector[index]
            rhs_value = group_constraint_values.get(group_value, group_constraint_values["default"])
            if isinstance(rhs_value, str):
                rhs_value = float(group_dataframe[rhs_value].sum())
            self.constraints.append(comparison_operator(group_coefficient_vector.T @ element_vars_in_group, rhs_value))

    def add_global_constraint(self, coefficient: Union[AnyStr, SupportsFloat], comparison: str, value: SupportsFloat):
        comparison_operator = getattr(operator, comparison)
        coefficient_vector = self._get_field_or_numeric_value(coefficient)
        self.constraints.append(comparison_operator(self.element_selection_variable.T @ coefficient_vector, value))

# COMMAND ----------

# DBTITLE 1,optimize, generate_recommendation_df, optimization_wrapper (unchanged from 3.0)
def optimize(program_table, program_dict: Union[str, Dict[str, Any]], backend_solver: str = cp.GLPK_MI):
    if isinstance(program_dict, str):
        program_dict = json.loads(program_dict)
    print("Program Table Shape:", program_table.shape)
    solver = CVXPYBooleanInterface(program_table, program_dict)
    reported_solutions = [solver.solve(backend_solver=backend_solver)]
    print("status:", reported_solutions[0]["status"], "| value:", reported_solutions[0]["result_value"])
    return reported_solutions


def generate_recommendation_df(scenario_w_obj, optimal_scenarios, params):
    scenario_w_obj = scenario_w_obj.copy()
    scenario_w_obj["scenario_selected"] = optimal_scenarios[0]["element_selection_variable"][:, 0]
    scenario_w_obj["scenario_selected"] = scenario_w_obj["scenario_selected"].round()
    recommended = scenario_w_obj.loc[scenario_w_obj["scenario_selected"] == 1]
    assert recommended.PROVIDER_ID.nunique() == recommended.shape[0], "Multiple scenario per HCP found"
    return recommended


def optimization_wrapper(scenario_w_obj, params):
    """Solves in params['optimization_in_buckets'] territory groups (GroupKFold on TERR_ID); infeasible buckets are skipped."""
    if params["optimization_in_buckets"] > 0:
        print(f"Perform optimization in {params['optimization_in_buckets']} buckets")
        group_kfold = GroupKFold(n_splits=params["optimization_in_buckets"])
        recommended_scenarios = pd.DataFrame()
        for iter_count, (_, test_index) in enumerate(group_kfold.split(scenario_w_obj, y=None, groups=scenario_w_obj["TERR_ID"].values)):
            cur = scenario_w_obj.iloc[test_index, :]
            print(f"fold {iter_count}: {cur.TERR_ID.nunique()} territories, {datetime.datetime.now():%H:%M:%S}")
            cur_optimal = optimize(cur, params)
            if not cur_optimal or cur_optimal[0]["element_selection_variable"] is None:
                print(f"Skipping fold {iter_count} due to infeasibility.")
                continue
            recommended_scenarios = pd.concat([recommended_scenarios, generate_recommendation_df(cur, cur_optimal, params)])
    else:
        optimal_scenarios = optimize(scenario_w_obj, params)
        recommended_scenarios = generate_recommendation_df(scenario_w_obj, optimal_scenarios, params)
    return recommended_scenarios

# COMMAND ----------

# DBTITLE 1,run_f2f_optimization: 3.0 parameters + checks (used by 03_02 and 04_02)
def run_f2f_optimization(df_scenarios_pd, call_budget, terr_call_limit):
    """3.0 params: maximise PRED_VALUE, one scenario per HCP, TOTAL_F2F <= terr_call_limit per territory and
    <= call_budget in total (inside each bucket, 3.0 behaviour). Buckets = territories - 1 (3.0); fewer than
    3 territories -> one problem (GroupKFold needs at least 2 buckets)."""
    import time, builtins
    assert len(df_scenarios_pd) > 0, "empty optimizer input (check 03_01 / 04_01 outputs)"
    n_terr = df_scenarios_pd.TERR_ID.nunique()
    params = {
        "element_level_objective_terms": {"max_hcp_value": {"coefficient": "PRED_VALUE"}},
        "global_constraints": {"call_capacity": {"coefficient": "TOTAL_F2F", "comparison": "le", "value": call_budget}},
        "group_constraints": {
            "one_scenario_per_hcp": {"group_column": "PROVIDER_ID", "coefficient": 1, "comparison": "eq",
                                     "group_constraint_values": {"default": 1}},
            "maximum_rep_detail_capacity": {"group_column": "TERR_ID", "coefficient": "TOTAL_F2F", "comparison": "le",
                                            "group_constraint_values": {"default": terr_call_limit}}},
        "display_result_statistics": True,
        "optimization_in_buckets": n_terr - 1 if n_terr - 1 >= 2 else 0,
        "minimize": False,
    }
    assert df_scenarios_pd.PROVIDER_ID.notna().all() and df_scenarios_pd.TERR_ID.notna().all()
    t0 = time.time()
    rec = optimization_wrapper(df_scenarios_pd, params)
    by_terr = rec.groupby("TERR_ID").TOTAL_F2F.sum()
    chk = {"hcps_in": int(df_scenarios_pd.PROVIDER_ID.nunique()), "hcps_out": int(rec.PROVIDER_ID.nunique()),
           "rows_out": int(len(rec)), "territories": int(n_terr), "buckets": params["optimization_in_buckets"],
           "calls_total": int(rec.TOTAL_F2F.sum()), "max_calls_per_territory": int(by_terr.max()) if len(by_terr) else 0,
           "hcps_by_calls": {int(k): int(v) for k, v in rec.TOTAL_F2F.value_counts().sort_index().items()},
           "pred_nbrx_total": float(rec.PRED_VALUE.sum()), "minutes": builtins.round((time.time() - t0) / 60, 1)}   # builtins: the 3.0 helpers import pyspark functions with *
    print(json.dumps(chk, indent=1))
    # One scenario per HCP inside each bucket (3.0). An HCP aligned to territories in two buckets keeps one row per
    # territory, as in 3.0 (reported, not changed).
    chk["hcps_with_rows_in_2plus_territories"] = int((rec.groupby("PROVIDER_ID").TERR_ID.nunique() > 1).sum())
    print("HCPs with rows in 2+ territories:", chk["hcps_with_rows_in_2plus_territories"])
    assert not rec.duplicated(["PROVIDER_ID", "TERR_ID"]).any(), "more than one scenario for an HCP in a territory"
    assert chk["max_calls_per_territory"] <= terr_call_limit, "territory call limit exceeded"
    if chk["hcps_out"] < chk["hcps_in"]:
        print(f"WARNING: {chk['hcps_in'] - chk['hcps_out']:,} HCPs dropped (infeasible buckets were skipped, as in 3.0)")
    return rec, chk

# COMMAND ----------

# DBTITLE 1,run_national_optimization: 3.0 speaker-program parameters (one national budget) + checks
def run_national_optimization(df_scenarios_pd, budget_share):
    """3.0 speaker-program params (03_02 / 04_02 national level): maximise PRED_VALUE, one scenario per HCP,
    TOTAL_F2F <= budget_share x HCPs in total for the whole country; no territory limit, no buckets."""
    import time, builtins
    assert len(df_scenarios_pd) > 0, "empty optimizer input (check 03_01 / 04_01 outputs)"
    assert df_scenarios_pd.PROVIDER_ID.notna().all()
    budget = int(budget_share * df_scenarios_pd.PROVIDER_ID.nunique())   # 3.0: int(0.2 * distinct HCPs)
    params = {
        "element_level_objective_terms": {"max_hcp_value": {"coefficient": "PRED_VALUE"}},
        "global_constraints": {"call_capacity": {"coefficient": "TOTAL_F2F", "comparison": "le", "value": budget}},
        "group_constraints": {
            "one_scenario_per_hcp": {"group_column": "PROVIDER_ID", "coefficient": 1, "comparison": "eq",
                                     "group_constraint_values": {"default": 1}}},
        "display_result_statistics": True,
        "optimization_in_buckets": 0,
        "minimize": False,
    }
    t0 = time.time()
    if set(df_scenarios_pd.TOTAL_F2F.unique()) == {0, 1}:
        # Exact shortcut for 0 / 1 actions (speaker programs): with one unit budget and no other limit, the optimum gives
        # 1 action to the HCPs with the largest positive gain PRED_VALUE(1) - PRED_VALUE(0), up to the budget (ties: PROVIDER_ID).
        # Same result as the GLPK problem above, which takes too long on 130k rows (one constraint per HCP).
        # An HCP in several territories has the same predictions in each; its first territory row (TERR_ID order) is kept.
        d = df_scenarios_pd.sort_values(["PROVIDER_ID", "TERR_ID"]) if "TERR_ID" in df_scenarios_pd else df_scenarios_pd.sort_values("PROVIDER_ID")
        p = d.drop_duplicates(["PROVIDER_ID", "TOTAL_F2F"]).pivot(index="PROVIDER_ID", columns="TOTAL_F2F", values="PRED_VALUE")
        gain = (p[1] - p[0]).rename("GAIN").reset_index().sort_values(["GAIN", "PROVIDER_ID"], ascending=[False, True])
        picked = set(gain[gain.GAIN > 0].head(budget).PROVIDER_ID)
        want = np.where(d.PROVIDER_ID.isin(picked), 1, 0)
        rec = d[d.TOTAL_F2F.values == want].drop_duplicates("PROVIDER_ID").copy()
        rec["scenario_selected"] = 1.0
    else:
        rec = optimization_wrapper(df_scenarios_pd, params)
    chk = {"hcps_in": int(df_scenarios_pd.PROVIDER_ID.nunique()), "hcps_out": int(rec.PROVIDER_ID.nunique()),
           "rows_out": int(len(rec)), "budget": budget, "actions_total": int(rec.TOTAL_F2F.sum()),
           "hcps_by_actions": {int(k): int(v) for k, v in rec.TOTAL_F2F.value_counts().sort_index().items()},
           "pred_nbrx_total": float(rec.PRED_VALUE.sum()), "minutes": builtins.round((time.time() - t0) / 60, 1)}
    print(json.dumps(chk, indent=1))
    assert chk["hcps_out"] == chk["hcps_in"] == chk["rows_out"], "one scenario per HCP"
    assert chk["actions_total"] <= budget, "national budget exceeded"
    return rec, chk