from source.consts.questionnaires_names import Questionnaire
from numpy import inf

THRESHOLDS = {
    Questionnaire.dshi_pre: {
        "No lifetime D-SIB": {"value": 0, "geq": 0, "lower": 1},
        "Occasional D-SIB": {"value": 1, "geq": 1, "lower": 5},
        "Repetitive D-SIB": {"value": 2, "geq": 5, "lower": inf},
    },

    # all cssrs
    Questionnaire.c_ssrs: {
        'No serious suicidal ideation':{"value": 0, "geq": 0, "lower": 4},
        'serious suicidal ideation':{"value": 1, "geq": 3, "lower": 6},
    }
}


