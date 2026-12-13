from old.consts.subsets_of_questionnaires import c_ssrs_life_values_map, c_ssrs_2weeks_values_map



def calculate_c_ssrs_individual_score(df, severity):
    """
    Calculate an individual C-SSRS score based on the provided severity level.

    For 'idea' severity, only questions with severity 5 or lower are used.
    For 'stb' severity, all questions are considered.

    Args:
        df (pandas.DataFrame): DataFrame with C-SSRS responses.
        severity (str): Either 'idea' or 'stb'.

    Returns:
        pandas.Series: Series with the individual score for each row.

    Raises:
        ValueError: If severity is not 'idea' or 'stb'.
    """
    # Map question names to their severity values.
    question_severity = {
        'c_ssrs_1': 1,
        'c_ssrs_2': 2,
        'c_ssrs_3': 3,
        'c_ssrs_4': 4,
        'c_ssrs_5': 5,
        'c_ssrs_6': 6,
        'c_ssrs_last_visit_6': 6
    }

    if severity == 'idea':
        # Exclude questions with a severity value greater than 5.
        questions_to_exclude = [q for q, value in question_severity.items() if value > 5]
        for question in questions_to_exclude:
            question_severity.pop(question)
    elif severity != 'stb':
        raise ValueError("Severity must be either 'idea' or 'stb'.")

    # Compute the maximal severity score per row.
    return get_max_index(df, question_severity)


def get_max_index(df, questions_values_map):
    """
    Determine the maximal severity index with a positive answer for each row.

    Multiplies the DataFrame values by the corresponding severity values
    and then takes the maximum value across the relevant questions.

    Args:
        df (pandas.DataFrame): DataFrame containing questionnaire_scores answers.
        questions_values_map (dict): Mapping of question names to their severity values.

    Returns:
        pandas.Series: The maximum severity score for each row.
    """
    # Ensure the DataFrame contains only the relevant columns in the order of the map.
    relevant_columns = list(questions_values_map.keys())
    weighted_answers = df[relevant_columns].copy()

    # Multiply each column by its associated severity value.
    for column, weight in questions_values_map.items():
        weighted_answers[column] = weighted_answers[column] * weight

    # Compute the maximum weighted answer for each row.
    max_severity_score = weighted_answers.max(axis=1)
    return max_severity_score


def c_ssrs_roll_negative(df, c_ssrs_columns):
    """
    For rows where the first two CSSRS items are 0 and the remaining items are missing,
    impute those missing responses with 0.

    Args:
        df (pandas.DataFrame): DataFrame containing CSSRS responses.
        c_ssrs_columns (list): List of CSSRS question column names.

    Returns:
        pandas.DataFrame: DataFrame with the imputed values.
    """
    # Ensure we are working with a list.
    columns = list(c_ssrs_columns)

    # Identify rows where the first two questions are 0.
    first_two_zero = (df[columns[0]] == 0) & (df[columns[1]] == 0)
    # Identify rows where all other questions (from the 3rd column onward) are NaN.
    remaining_missing = df[columns[2:]].isna().all(axis=1)

    # Create a mask for rows meeting both conditions.
    mask = first_two_zero & remaining_missing

    # Impute the missing values (in columns 3 onward) with 0.
    df.loc[mask, columns[2:]] = 0

    return df




def calculate_clinician_c_ssrs_individual_score(df, score_info, rolling_negative):
    if score_info['agg_method'] == 'max':
        if rolling_negative:
            df = c_ssrs_roll_negative(df, score_info['columns'])

        c_ssrs_values_map = {value: (idx + 1) for idx, value in enumerate(score_info['columns'])}
        score = get_max_index(df, c_ssrs_values_map)

    elif score_info['agg_method'] == 'no':
        score = df[score_info['columns']]
    else:
        raise ValueError

    return score


def calculate_intake_c_ssrs_individual_score(df, severity='stb', time='life'):
    # ToDo add imputation from 2 weeks -> life

    if time == 'life':
        c_ssrs_values_map = c_ssrs_life_values_map

    elif time == '2weeks':
        c_ssrs_values_map = c_ssrs_2weeks_values_map

    elif time == 'recent':
        c_ssrs_values_map = c_ssrs_2weeks_values_map
        c_ssrs_values_map['c_ssrs_6_3month'] = 6
    else:
        raise ValueError

    if severity == 'idea':
        stb_questions = [i for i in c_ssrs_values_map.keys() if c_ssrs_values_map[i] > 5]
        for question in stb_questions:
            c_ssrs_values_map.pop(question)
    elif severity == 'stb':
        pass
    else:
        raise ValueError

    agg_score = get_max_index(df, c_ssrs_values_map)

    return agg_score

