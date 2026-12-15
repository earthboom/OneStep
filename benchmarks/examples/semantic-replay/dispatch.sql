WITH prioritized AS (
    SELECT id, route, owner, score, coalesce(urgent, 0) AS priority
    FROM job
), by_owner AS (
    SELECT *, row_number() OVER (
        PARTITION BY route, owner ORDER BY priority DESC, score DESC, id
    ) AS owner_position
    FROM prioritized
), by_route AS (
    SELECT *, row_number() OVER (
        PARTITION BY route ORDER BY priority DESC, score DESC, id
    ) AS route_position
    FROM by_owner
    WHERE owner_position = 1
)
SELECT id FROM by_route WHERE route_position <= 2 ORDER BY route, route_position;
