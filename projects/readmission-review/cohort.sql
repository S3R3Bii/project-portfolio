-- One eligible encounter per person. Encounter ID orders the selection;
-- it does not establish a clinical timeline or a prospective validation.
WITH eligible AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY patient_nbr ORDER BY CAST(encounter_id AS INTEGER)
           ) AS rn
    FROM encounters
    WHERE discharge_disposition_id IN (1, 6, 8)
)
SELECT patient_nbr,
       number_inpatient, number_outpatient, number_emergency,
       time_in_hospital, num_lab_procedures, num_procedures,
       num_medications, number_diagnoses,
       CAST(discharge_disposition_id AS TEXT) AS discharge,
       CAST(admission_type_id AS TEXT) AS admission,
       insulin, diabetesMed, "change" AS med_change,
       CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END AS early_return
FROM eligible
WHERE rn = 1
ORDER BY patient_nbr;
