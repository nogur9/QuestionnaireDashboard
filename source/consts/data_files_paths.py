import os

# Resolve data files from the repository root so the app finds them
# regardless of the process working directory.
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _p(path: str) -> str:
    if os.path.isabs(path):
        return path
    return os.path.normpath(os.path.join(_REPO_ROOT, path))


# metadata
METADATA_DIR = _p("Data/external/metadata")

scmci_path_df = os.path.join(METADATA_DIR, "Depression_Clinic_SCMCI_study_measures_2024.xlsx")
stepped_data_dict_path = os.path.join(METADATA_DIR, "data_dictionary", "SteppedCareIPC2025_DataDictionary_2026-05-21.csv") #ToDo: path
DataDictionary_path_df = os.path.join(METADATA_DIR, "data_dictionary", "ImmiRiskIPT2022_DataDictionary_2025-06-18.csv")


# ETL_IMMI rules
ETL_RULES_DIR = _p(r"Data/external/ETL_rules")
exceptional_items_path_df = os.path.join(ETL_RULES_DIR, "questions_excluded_from_scores_calculation.xlsx")
default_merge_solution_path = os.path.join(ETL_RULES_DIR, "columns_to_apply_default_merge_solution.csv")


# additional data
EXPERIMENT_DATA_DIR = _p(r"Data/external/experiment_based_data")
app_patient_ids_path = os.path.join(EXPERIMENT_DATA_DIR, "APP_patient_ids.csv") # ILA research


# raw data
redcap_raw_data = _p(r"Data/raw/ImmiRiskIPT2022_DATA_2024-05-02_1230.csv")
qualtrics_raw_data = _p(r"Data/raw/Schneider Depression Clinic Database.csv")
qualtrics_imputation_raw_data = _p(r"Data/external/Student_Clinician_data_2021.csv")
stepped_raw_data = _p(r"Data/raw/only_updated/SteppedCareIPC2025_DATA_2026-06-02_1022.csv")
redcap_new_data = _p(r"Data/raw/ImmiRiskIPT2022_DATA_2026-01-12_0902.csv")


# data_cleaning_instructions
DATA_CLEANING_INSTRUCTIONS_DIR = _p(r"Data/external/data_cleaning_instructions")
invalid_columns_path_df = os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "invalid_columns.xlsx")
numeric_variables_range_path_df = os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "numeric_variables_valid_range.xlsx")
missing_age_path = os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "missing_age.csv")
missing_gender_path = os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "missing_gender.csv")
missing_qualified_ipc_path =  os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "missing_qualified_ipc.csv")
missing_type_treat_path =  os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "missing_treat_type.xlsx")
fixing_age_path = os.path.join(DATA_CLEANING_INSTRUCTIONS_DIR, "invalid_age.csv")
GROUP_IMPUTATION_FILE = _p(r"Data/external/data_cleaning_instructions/group_imputations_2.xlsx")
STEPPED_GROUP_IMPUTATION_FILE = _p(r"Data/external/data_cleaning_instructions/group_imputations_Stepped_Care.xlsx")
stepped_didnt_start_ids_path = _p(r"Data/external/data_cleaning_instructions/stepped_did_not_start.csv")
# column names
COLUMNS_NAMES_DIR = _p(r"Data/external/variables_assignments")

immi_column_names_path = os.path.join(COLUMNS_NAMES_DIR, "immi_risk_column_names.xlsx")
qualtrics_column_names_path = os.path.join(COLUMNS_NAMES_DIR, "qualtrics_column_names.xlsx")
participant_types_file_path = os.path.join(COLUMNS_NAMES_DIR, "participant_types.csv")


# mappings
imputation_map_path = os.path.join(COLUMNS_NAMES_DIR, "column_names_matching", "imputation_map.csv")
stepped_care_map_path = os.path.join(COLUMNS_NAMES_DIR, "column_names_matching", "stepped_care_column_renames_map.csv")
questionnaires_database_names_map_path = os.path.join(COLUMNS_NAMES_DIR, "column_names_matching", "questionnaires_database_names_map.xlsx")
stepped_care_cssrs_renames_path = os.path.join(COLUMNS_NAMES_DIR, "column_names_matching", "stepped_care_cssrs_renames.csv")

# custom composite scores
CUSTOM_SCORES_DIR = _p(r"Data/external/custom_scores")
personalized_treatment_custom_scores_path = os.path.join(
    CUSTOM_SCORES_DIR, "personalized_treatment_project_new.xlsx"
)
sci_af_ca_subscales_path = os.path.join(CUSTOM_SCORES_DIR, "sci_af_subscales.csv")
sci_mother_subscales_path = os.path.join(CUSTOM_SCORES_DIR, "sci-mother.csv")
sci_clin_subscales_path = os.path.join(CUSTOM_SCORES_DIR, "sci-clin.csv")


