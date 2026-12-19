{#- Convert a GTFS time text "HH:MM:SS" into seconds after midnight.
    GTFS allows hours above 23 (e.g. "25:10:00" for 01:10 the next day). Empty text becomes NULL. -#}
{% macro gtfs_seconds(column) -%}
    (toUInt32OrNull(splitByChar(':', trim({{ column }}))[1]) * 3600
     + toUInt32OrNull(splitByChar(':', trim({{ column }}))[2]) * 60
     + toUInt32OrNull(splitByChar(':', trim({{ column }}))[3]))
{%- endmacro %}

{#- Format seconds after midnight as "HH:MM". -#}
{% macro seconds_to_hhmm(column) -%}
    concat(leftPad(toString(intDiv({{ column }}, 3600)), 2, '0'), ':',
           leftPad(toString(intDiv({{ column }} % 3600, 60)), 2, '0'))
{%- endmacro %}

{#- Keep only rows of the newest feed version. -#}
{% macro latest_feed_version() -%}
    (SELECT feed_version FROM {{ ref('stg_feed_versions') }} WHERE version_rank = 1)
{%- endmacro %}
