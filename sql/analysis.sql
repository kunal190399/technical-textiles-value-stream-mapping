CREATE VIEW batch_times AS
SELECT b.batch, b.arrival, b.release, b.receipt, b.reworked,
       b.receipt-b.release AS floor_lead, b.receipt-b.arrival AS order_lead,
       SUM(CASE WHEN kind='release_hold' THEN end_min-start_min ELSE 0 END) AS hold_min,
       SUM(CASE WHEN kind='queue' THEN end_min-start_min ELSE 0 END) AS queue_min,
       SUM(CASE WHEN kind='setup' THEN end_min-start_min ELSE 0 END) AS setup_min,
       SUM(CASE WHEN kind='process' THEN end_min-start_min ELSE 0 END) AS process_min,
       SUM(CASE WHEN kind='rework' THEN end_min-start_min ELSE 0 END) AS rework_min
FROM batches b JOIN events e ON b.batch=e.batch GROUP BY b.batch;

CREATE VIEW station_times AS
SELECT station,kind,COUNT(*) AS intervals,SUM(end_min-start_min) AS total_min
FROM events GROUP BY station,kind;
