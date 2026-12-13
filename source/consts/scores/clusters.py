from __future__ import annotations

from typing import Dict, List

import pandas as pd

from source.consts.data_files_paths import (
    sci_af_ca_subscales_path,
    sci_clin_subscales_path,
    sci_mother_subscales_path,
)
from source.consts.questionnaires_names import Questionnaire
from source.data_processing.questionnaire_scores.computation.c_ssrs.cssrs_clin_columns import IDEATION_2WEEKS

def _sdq_item(n: int, suffix: str = '') -> str:
    return f'sdq_{n}{suffix}'


def _build_sdq_clusters(suffix: str = '', cluster_prefix: str = 'SDQ') -> dict[str, list[str]]:
    return {
        f'{cluster_prefix}_Conduct': [_sdq_item(i, suffix) for i in (5, 7, 12, 18, 22)],
        f'{cluster_prefix}_Emo': [_sdq_item(i, suffix) for i in (3, 8, 13, 16, 24)],
        f'{cluster_prefix}_Hyper': [_sdq_item(i, suffix) for i in (2, 10, 15, 21, 25)],
        f'{cluster_prefix}_Peer': [_sdq_item(i, suffix) for i in (6, 11, 14, 19, 23)],
        # f'{cluster_prefix}_Prosocial_Behavior': [_sdq_item(i, suffix) for i in (1, 4, 9, 17, 20)],
        # 'SDQ_Externalizing': conduct_columns + hyper_columns,
        # 'SDQ_Internalizing': emo_columns + peer_columns,
    }


SDQ_clusters = _build_sdq_clusters()
SDQ_parents_m_clusters = _build_sdq_clusters('_parents_m', 'SDQ_parents')
SDQ_parents_f_clusters = _build_sdq_clusters('_parents_f', 'SDQ_parents')


def _normalize_sci_subscale_name(questionnaire_prefix: str, subscale: str) -> str:
    return f"{questionnaire_prefix}_{subscale.lower().replace(' ', '_')}"


def _build_sci_subscale_clusters(csv_path: str, questionnaire_prefix: str) -> Dict[str, List[str]]:
    """Build SCI subscale clusters from a CSV with item and sub-scale columns."""
    subscales_df = pd.read_csv(csv_path, encoding="utf-8", usecols=["item", "sub-scale"])
    clusters: Dict[str, List[str]] = {}
    for subscale, group in subscales_df.groupby("sub-scale"):
        clusters[_normalize_sci_subscale_name(questionnaire_prefix, subscale)] = group["item"].tolist()
    return clusters


SCI_AF_CA_clusters = _build_sci_subscale_clusters(sci_af_ca_subscales_path, "sci_af_ca")
SCI_MOTHER_clusters = _build_sci_subscale_clusters(sci_mother_subscales_path, "sci_mother")
SCI_CLIN_clusters = _build_sci_subscale_clusters(sci_clin_subscales_path, "scs_clin")

Clusters = {

    Questionnaire.sdq: SDQ_clusters,
    Questionnaire.sdq_parents_m: SDQ_parents_m_clusters,
    Questionnaire.sdq_parents_f: SDQ_parents_f_clusters,
    Questionnaire.erq_m: {
        'erq_m_Cognitive Reappraisal': ['erq_1_m', 'erq_3_m', 'erq_5_m', 'erq_7_m', 'erq_8_m', 'erq_10_m'],
        'erq_m_Expressive Suppression': ['erq_2_m', 'erq_4_m', 'erq_6_m', 'erq_9_m'],
    },
    Questionnaire.erq_f: {
        'erq_f_Cognitive Reappraisal': ['erq_1_f', 'erq_3_f', 'erq_5_f', 'erq_7_f', 'erq_8_f', 'erq_10_f'],
        'erq_f_Expressive Suppression': ['erq_2_f', 'erq_4_f', 'erq_6_f', 'erq_9_f'],
    },

    Questionnaire.erc_rc: {
        'ecr_rc_anxiety': ['erc_rc_1', 'erc_rc_2', 'erc_rc_3', 'erc_rc_4', 'erc_rc_5', 'erc_rc_6'],
        'ecr_rc_avoidance': ['erc_rc_7', 'erc_rc_8', 'erc_rc_9', 'erc_rc_10', 'erc_rc_11', 'erc_rc_12']
    },
    Questionnaire.mast: {
    'mast_al': ['mast_1', 'mast_5', 'mast_6', 'mast_13', 'mast_18', 'mast_19', 'mast_25', 'mast_28'],
    'mast_rl': ['mast_2', 'mast_9', 'mast_14', 'mast_15', 'mast_16', 'mast_21', 'mast_30'],
    'mast_ad': ['mast_8', 'mast_17', 'mast_22', 'mast_23', 'mast_26', 'mast_27', 'mast_29'],
    'mast_rd': ['mast_3', 'mast_4', 'mast_7', 'mast_10', 'mast_11', 'mast_12', 'mast_20', 'mast_24']},
    Questionnaire.erq_ca: {
        'erq_ca_Cognitive Reappraisal': ['erq_ca_1', 'erq_ca_3', 'erq_ca_5', 'erq_ca_7', 'erq_ca_8', 'erq_ca_10'],
        'erq_ca_Expressive Suppression': ['erq_ca_2', 'erq_ca_4', 'erq_ca_6', 'erq_ca_9'],
    },
    Questionnaire.ders: {
    'ders_Nonacceptance_Emotional': ['ders_11', 'ders_12', 'ders_21', 'ders_23', 'ders_25', 'ders_29'],
    'ders_Difficulty_Goal_Directed': ['ders_13', 'ders_18', 'ders_20', 'ders_26', 'ders_33'],
    'ders_Difficulty_Impulse_Control': ['ders_3', 'ders_14', 'ders_19', 'ders_24', 'ders_27', 'ders_32'],
    'ders_Lack_Emotional_Awareness': ['ders_2', 'ders_6', 'ders_8', 'ders_10', 'ders_17', 'ders_34'],
    'ders_Limited_Regulation_Strategies': ['ders_15', 'ders_16', 'ders_22', 'ders_28',
                                            'ders_30', 'ders_31', 'ders_35', 'ders_36'],
    'ders_Lack_Clarity': ['ders_1', 'ders_4', 'ders_5', 'ders_7', 'ders_9'],
    },
    Questionnaire.wai: {
    'wai_goal': ['wai_4', 'wai_6', 'wai_8', 'wai_11'],
    'wai_task': ['wai_1', 'wai_2', 'wai_10', 'wai_12'],
    'wai_bond': ['wai_3', 'wai_5', 'wai_7', 'wai_9'],
    },
    Questionnaire.wai_immirisk_clin: {
        'wai_goal': ['wai_t_immi_4_clin', 'wai_t_immi_6_clin', 'wai_t_immi_8_clin', 'wai_t_immi_11_clin'],
        'wai_task': ['wai_t_immi_1_clin', 'wai_t_immi_2_clin', 'wai_t_immi_10_clin', 'wai_t_immi_12_clin'],
        'wai_bond': ['wai_t_immi_3_clin', 'wai_t_immi_5_clin', 'wai_t_immi_7_clin', 'wai_t_immi_9_clin'],
    },
    Questionnaire.inq: {

    'INQ_Thwarted Belongingness': ['inq_7', 'inq_8',  'inq_9', 'inq_10',
                                    'inq_11', 'inq_12', 'inq_13',  'inq_14', 'inq_15'],
    'INQ_Perceived Burdensomeness': ['inq_1', 'inq_2',  'inq_3',
                                     'inq_4','inq_5', 'inq_6']
    },
    Questionnaire.swan_m:  {
        'swan_m_inattentive_score': [f'swan_{i}_m' for i in range(1, 10)],
        'swan_m_impulsive_score': [f'swan_{i}_m' for i in range(10, 19)]
    },
    Questionnaire.ders_p_m: {
        'ders_p_m_Nonacceptance_Emotional': ['ders_11_p_m', 'ders_12_p_m', 'ders_21_p_m', 'ders_23_p_m',
                                         'ders_25_p_m', 'ders_29_p_m'],
        'ders_p_m_Difficulty_Goal_Directed': ['ders_13_p_m', 'ders_18_p_m', 'ders_20_p_m', 'ders_26_p_m',
                                          'ders_33_p_m'],
        'ders_p_m_Difficulty_Impulse_Control': ['ders_3_p_m', 'ders_14_p_m', 'ders_19_p_m', 'ders_24_p_m',
                                            'ders_27_p_m', 'ders_32_p_m'],
        'ders_p_m_Lack_Emotional_Awareness': ['ders_2_p_m', 'ders_6_p_m', 'ders_8_p_m', 'ders_10_p_m',
                                          'ders_17_p_m', 'ders_34_p_m'],
        'ders_p_m_Limited_Regulation_Strategies': ['ders_15_p_m', 'ders_16_p_m', 'ders_22_p_m', 'ders_28_p_m',
                                               'ders_30_p_m', 'ders_31_p_m', 'ders_35_p_m', 'ders_36_p_m'],
        'ders_p_m_Lack_Clarity': ['ders_1_p_m', 'ders_4_p_m', 'ders_5_p_m', 'ders_7_p_m', 'ders_9_p_m'],
    },
    Questionnaire.ders_p_f: {
        'ders_p_f_Nonacceptance_Emotional': ['ders_11_p_f', 'ders_12_p_f', 'ders_21_p_f', 'ders_23_p_f',
                                             'ders_25_p_f', 'ders_29_p_f'],
        'ders_p_f_Difficulty_Goal_Directed': ['ders_13_p_f', 'ders_18_p_f', 'ders_20_p_f', 'ders_26_p_f',
                                              'ders_33_p_f'],
        'ders_p_f_Difficulty_Impulse_Control': ['ders_3_p_f', 'ders_14_p_f', 'ders_19_p_f', 'ders_24_p_f',
                                                'ders_27_p_f', 'ders_32_p_f'],
        'ders_p_f_Lack_Emotional_Awareness': ['ders_2_p_f', 'ders_6_p_f', 'ders_8_p_f', 'ders_10_p_f',
                                              'ders_17_p_f', 'ders_34_p_f'],
        'ders_p_f_Limited_Regulation_Strategies': ['ders_15_p_f', 'ders_16_p_f', 'ders_22_p_f', 'ders_28_p_f',
                                                   'ders_30_p_f', 'ders_31_p_f', 'ders_35_p_f', 'ders_36_p_f'],
        'ders_p_f_Lack_Clarity': ['ders_1_p_f', 'ders_4_p_f', 'ders_5_p_f', 'ders_7_p_f', 'ders_9_p_f'],
    },
    Questionnaire.dass_m: {
        'DASS_DEPRESSION': ['dass_3_m', 'dass_5_m', 'dass_10_m', 'dass_13_m',
                            'dass_16_m','dass_17_m','dass_21_m'],

        'DASS_ANXIETY': ['dass_2_m','dass_4_m','dass_7_m','dass_9_m',
                         'dass_15_m','dass_19_m','dass_20_m'],

        'DASS_STRESS': ['dass_1_m','dass_6_m','dass_8_m',
                        'dass_11_m','dass_12_m','dass_14_m','dass_18_m']
    },
    Questionnaire.c_ssrs_intake:{
        'cssrs_score': ['c_ssrs_1_life', 'c_ssrs_2_life', 'c_ssrs_3_life',
                   'c_ssrs_4_life', 'c_ssrs_5_life', 'c_ssrs_6_life'],  #switch with general score?
        'c_ssrs_intake_2weeks_score': ['c_ssrs_1_2weeks', 'c_ssrs_2_2weeks',
                                 'c_ssrs_3_2weeks', 'c_ssrs_4_2weeks',
                                 'c_ssrs_5_2weeks', 'c_ssrs_6_2weeks'],
    },
    Questionnaire.SAS: {
        'SAS_School': [f'sas_{i}' for i in range(1, 7)],
        'SAS_Friends': [f'sas_{i}' for i in range(7, 16)],
        'SAS_Family': [f'sas_{i}' for i in range(16, 22)],
        'SAS_Dating': ['sas_22', 'sas_23'],
    },

    # Questionnaire.cssrs_c_intake: {'cssrs_c_intake_2weeks_score':
    #                                    ['cssrs_c_1_2w', 'cssrs_c_2_2w',
    #                                     'cssrs_c_3_2w', 'cssrs_c_4_2w',
    #                                     'cssrs_c_5_2w', 'cssrs_c_6_2w'],
    #                                }
    # Questionnaire.cshq_m: {},
    Questionnaire.sci_af_ca: SCI_AF_CA_clusters,
    Questionnaire.sci_mother: SCI_MOTHER_clusters,
    Questionnaire.scs_clin: SCI_CLIN_clusters,

}

