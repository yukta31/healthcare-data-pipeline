-- Do all care rows match a known hospital? Are key fields complete?
SELECT
  (SELECT COUNT(*) FROM `triple-circle-516618-c7.healthcare.hospitals`) AS hospital_rows,
  (SELECT COUNT(DISTINCT facility_id) FROM `triple-circle-516618-c7.healthcare.hospitals`) AS unique_hospitals,
  (SELECT COUNTIF(overall_rating IS NULL) FROM `triple-circle-516618-c7.healthcare.hospitals`) AS hospitals_missing_rating,
  (SELECT COUNT(*) FROM `triple-circle-516618-c7.healthcare.timely_care`) AS care_rows,
  (SELECT COUNT(*)
     FROM `triple-circle-516618-c7.healthcare.timely_care` c
     LEFT JOIN `triple-circle-516618-c7.healthcare.hospitals` h
       ON c.facility_id = h.facility_id
     WHERE h.facility_id IS NULL) AS care_rows_without_hospital;