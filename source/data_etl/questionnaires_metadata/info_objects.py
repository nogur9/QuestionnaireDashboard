from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from source.consts.enums import QuestionType, ScoringMethod, UniqueScoringMethod, C_SSRS_Scoring
from source.utils.question_types.question_type_utils import Validator
import pandas as pd
from source.consts.questionnaires_names import Questionnaire, get_questionnaire

@dataclass
class ScoringInfo:
    """Metadata for scoring logic of a questionnaire."""
    questionnaire_name: str
    aggregation_function: [ScoringMethod | UniqueScoringMethod | C_SSRS_Scoring]
    columns: List
    reversed_columns: Optional[List[str]]
    clusters: Optional[Dict[str, List[str]]]
    min_score: Optional[int] = None
    max_score: Optional[int] = None
    additional_aggregation_function: Optional[ScoringMethod | UniqueScoringMethod | C_SSRS_Scoring] = None
    additional_score_suffix: Optional[str] = None
    thresholds: Optional[Dict[str, Dict[str, Any]]] = None
    skip_main_score: Optional[bool] = False
    score_name: Optional[str] = None
    stepped_version: Optional[bool] = False

    def __repr__(self):
        return f"{self.questionnaire_name} Score method"


@dataclass
class ScoresList:
    """Holds a list of all scoring metadata and provides query methods."""
    scores: List[ScoringInfo]

    def get_by_questionnaire(self, questionnaire_name: str) -> Optional[ScoringInfo]:
        return next((s for s in self.scores if s.questionnaire_name == get_questionnaire(questionnaire_name)), None)



@dataclass
class QuestionInfo:
    """Metadata for a single question."""
    variable_name: str
    question_text: str
    question_type: QuestionType
    questionnaire_name: str
    questionnaire_alternative_name: str = "",
    is_timestamp: bool = False
    is_exceptional_item: bool = False
    ancestor: Optional[str] = None  # if type = checkbox
    choices: Optional[Dict[str, str]] = None  # value: meaning
    branching_logic: Optional[str] = None
    validator: Optional[Validator] = None
    step_questionnaire_name: Optional[str] = None
    project_source: Optional[str] = None
    parallel_question_name: Optional[str] = None

    def __repr__(self):
        return self.variable_name


@dataclass
class QuestionsList:
    """Holds a list of all questions' metadata and provides query methods."""
    questions: List[QuestionInfo]
    assert_presence: Optional[bool] = False

    def __post_init__(self):
        variables = [f"{q.variable_name}" for q in self.questions]
        unique_variables = set(variables)
        assert len(variables) == len(unique_variables)

    def update_parallel_question_name(self, variable_name: str, new_q_name: str) -> Optional[QuestionInfo]:
        for q in self.questions:
            if q.variable_name.lower() == variable_name.lower():
                q.parallel_question_name = new_q_name



    def get_by_variable_name(self, variable_name: str, project_source:str=None) -> Optional[QuestionInfo]:
        requested_qs = [q for q in self.questions if q.variable_name.lower() == variable_name.lower()]
        if len(requested_qs) == 0:
            if self.assert_presence:
                raise ValueError(f"question not found {variable_name}")
            return None

        elif len(requested_qs) > 1:
            if project_source is not None:
                requested_qs = [i for i in requested_qs if i.project_source == project_source]
            else:
                raise Warning(f"found duplicated question {variable_name}")

        return requested_qs[0]

    def get_timestamp_questions(self, get_q_names=False):
        if get_q_names:
            return [q.variable_name for q in self.questions if q.is_timestamp]
        else:
            return [q for q in self.questions if q.is_timestamp]

    def get_by_questionnaire(self, questionnaire_name: str, get_q_names=False):
        if get_q_names:
            return [q.variable_name for q in self.questions if q.questionnaire_name.lower() == questionnaire_name.lower()]
        else:
            return [q for q in self.questions if q.questionnaire_name.lower() == questionnaire_name.lower()]

    def search_by_label(self, word: str) -> List[QuestionInfo]:
        return [q for q in self.questions if word.lower() in q.question_text.lower()]

    def append(self, question_info: QuestionInfo):
        self.questions.append(question_info)

    def get_question_names(self):
        return [i.variable_name for i in self.questions]




@dataclass
class QuestionnaireInfo:
    """Metadata for a single questionnaire."""
    name: str
    items: List[str]
    participant_type: Optional[str] = None
    exceptional_items: List[str] = field(default_factory=list)
    timestamp_items: List[str] = field(default_factory=list)
    scoring_info:ScoringInfo = None
    questionnaire_alternative_name: str = None,
    Abbreviated_Name:Optional[str] = None
    Full_Name:Optional[str] = None
    Description:Optional[str] = None
    Reference:Optional[str] = None
    Scoring_Instructions:Optional[str] = None
    project_source: Optional[str] = None
    items_outside_project: Optional[List[QuestionInfo]] = None
    parallel_questionnaire: Optional[str] = None

    def __repr__(self):
        return self.name

    def get_standard_questions(self) -> List[str]:
        questions = [q for q in self.items if (q not in self.exceptional_items) and \
                                              (q not in self.timestamp_items)]
        return questions

@dataclass
class QuestionnairesList:
    """Holds a list of all questionnaires' metadata and provides query methods."""
    questionnaires: List[QuestionnaireInfo]

    def filter_questionnaires(self, subset: List[str]):
        subset = [i.lower() for i in subset]
        self.questionnaires = [q for q in self.questionnaires if q.name.lower() in subset]
        return self

    #
    # def get_by_questionnaire(self, questionnaire_name: str) -> Optional[ScoringInfo]:
    #     return next((s for s in self.scores if s.questionnaire_name == get_questionnaire(questionnaire_name)), None)


    def get_by_name(self, questionnaire, raise_warning=False) -> Optional[QuestionnaireInfo]:
        if type(questionnaire) == str:
            requested_q = [q for q in self.questionnaires if q.name.lower() == questionnaire.lower()]
            if len(requested_q) == 0:
                requested_q = [q for q in self.questionnaires if get_questionnaire(q.name.lower()) == get_questionnaire(questionnaire.lower())]
        elif type(questionnaire) == Questionnaire:
            requested_q = [q for q in self.questionnaires if get_questionnaire(q.name.lower()) == questionnaire]
        else: raise TypeError

        if raise_warning:
            if len(requested_q) == 0:
                raise Warning(f"questionnaire not found {questionnaire}")

            elif len(requested_q) > 1:
                raise Warning(f"found duplicated questionnaire {questionnaire}")

        elif len(requested_q) == 0:
                return None

        return requested_q[0]

    def get_all_questionnaires(self) -> List[str]:
        all_questionnaires = [q.name for q in self.questionnaires]
        return all_questionnaires

    def get_questionnaires_desc(self):
        qs = [{'name': q.name, 'Description':q.Description} for \
         q in self.questionnaires if q.Description is not None]
        return pd.DataFrame(qs)


    def get_columns_per_questionnaire(self) -> Dict[str, List[str]]:
        map = {q.name: q.items for q in self.questionnaires}
        return map
