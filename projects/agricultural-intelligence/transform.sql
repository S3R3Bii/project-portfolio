-- Source units remain nominal USD. One input observation per calendar month.
SELECT replace(period, 'M', '-') AS month,
       beans, meal, oil,
       (44.0 * meal + 11.0 * oil - 60.0 * beans) * 0.00045359237 AS spread,
       gas, crude
FROM monthly_quotes
ORDER BY period;
