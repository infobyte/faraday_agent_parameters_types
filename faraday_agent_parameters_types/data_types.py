from faraday_agent_parameters_types.custom_types import (
    faraday_integer,
    faraday_string,
    faraday_text,
    faraday_boolean,
    faraday_list,
    faraday_domains_list,
    faraday_int_range,
    faraday_ip,
    faraday_float,
    faraday_url,
    faraday_password,
)

DATA_TYPE = {
    "integer": faraday_integer.FaradayIntegerSchema(),
    "string": faraday_string.FaradayStringSchema(),
    "text": faraday_text.FaradayTextSchema(),
    "boolean": faraday_boolean.FaradayBooleanSchema(),
    "list": faraday_list.FaradayListSchema(),
    "domains": faraday_domains_list.FaradayDomainsListSchema(),
    "range": faraday_int_range.FaradayRangeSchema(),
    "ip": faraday_ip.FaradayIPSchema(),
    "float": faraday_float.FaradayFloatSchema(),
    "url": faraday_url.FaradayUrlSchema(),
    "password": faraday_password.FaradayPasswordSchema(),
}
