{% macro rupees(expression) %}
    round(coalesce({{ expression }}, 0), 2)
{% endmacro %}
