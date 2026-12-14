#!/usr/bin/env python

"""Tests for `faraday_agent_parameters_types` package."""

import pytest
from marshmallow import ValidationError, Schema

from faraday_agent_parameters_types.data_types import DATA_TYPE
from faraday_agent_parameters_types.utils import deserialize_param, serialize_param, type_validate

from faraday_agent_parameters_types.custom_types import (
    faraday_integer,
    faraday_string,
    faraday_text,
    faraday_boolean,
    faraday_list,
    faraday_int_range,
    faraday_ip,
    faraday_float,
    faraday_url,
    faraday_domains_list,
    faraday_password,
)

from ipaddress import IPv4Address, IPv6Address

indentify_dict = [
    {"obj": {"type": "integer"}, "class": faraday_integer.FaradayIntegerSchema()},
    {"obj": {"type": "range"}, "class": faraday_int_range.FaradayRangeSchema()},
    {"obj": {"type": "string"}, "class": faraday_string.FaradayStringSchema()},
    {"obj": {"type": "text"}, "class": faraday_text.FaradayTextSchema()},
    {"obj": {"type": "boolean"}, "class": faraday_boolean.FaradayBooleanSchema()},
    {
        "obj": {"type": "list", "composed": ["integer", "string"]},
        "class": faraday_list.FaradayListSchema(),
    },
    {
        "obj": {"type": "domains"},
        "class": faraday_domains_list.FaradayDomainsListSchema(),
    },
    {"obj": {"type": "ip"}, "class": faraday_ip.FaradayIPSchema()},
    {"obj": {"type": "float"}, "class": faraday_float.FaradayFloatSchema()},
    {"obj": {"type": "password"}, "class": faraday_password.FaradayPasswordSchema()},
]

field_dict = [
    # INT
    {
        "obj": {"type": "integer"},
        "class": faraday_integer.FaradayIntegerSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": 1, "value": 1},
                    {"data": 1.5, "value": 1},
                    {"data": "1", "value": 1},
                ],
            },
            "ser": {
                "fields": [
                    {"data": 1, "value": 1},
                    {"data": 1.5, "value": 1},
                    {"data": "1", "value": 1},
                ],
            },
        },
        "invalid": ["test", {"data": "text"}, ["test", "test2"]],
    },
    # STRING
    {
        "obj": {"type": "string"},
        "class": faraday_string.FaradayStringSchema(),
        "valid": {
            "deser": {
                "fields": [{"data": "text_string", "value": "text_string"}],
            },
            "ser": {
                "fields": [{"data": "text_string", "value": "text_string"}],
            },
        },
        "invalid": [{"Test": 2}, ["test"], "a" * 257],
    },
    # TEXT
    {
        "obj": {"type": "text"},
        "class": faraday_text.FaradayTextSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": "text_string", "value": "text_string"},
                    {"data": "a" * 257, "value": "a" * 257},  # Longer than a string allows
                    {"data": "a" * 401, "value": "a" * 401},
                    {"data": "a" * 1031, "value": "a" * 1031},
                    {"data": "a" * 8192, "value": "a" * 8192},  # Max length is 8192
                ],
            },
            "ser": {
                "fields": [
                    {"data": "text_string", "value": "text_string"},
                    {"data": "a" * 1031, "value": "a" * 1031},
                    {"data": "a" * 8192, "value": "a" * 8192},  # Max length is 8192
                ],
            },
        },
        "invalid": [{"Test": 2}, ["test"], "a" * 8193],
    },
    # BOOL
    {
        "obj": {"type": "boolean"},
        "class": faraday_boolean.FaradayBooleanSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": True, "value": True},
                    {"data": "true", "value": True},
                    {"data": 1, "value": True},
                ],
            },
            "ser": {
                "fields": [
                    {"data": True, "value": True},
                    {"data": "true", "value": True},
                    {"data": 1, "value": True},
                ],
            },
        },
        "invalid": [
            "test",
            {"data": "test"},
            {"data": 3},
            3,
            ["3"],
        ],
    },
    # LIST
    {
        "obj": {"type": "list", "composed": (int, str)},
        "class": faraday_list.FaradayListSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {
                        "data": [1, "test_data"],
                        "value": [1, "test_data"],
                    }
                ],
            },
            "ser": {
                "fields": [
                    {
                        "data": [1, "test_data"],
                        "value": [1, "test_data"],
                    }
                ],
            },
        },
        "invalid": [
            "test",
            {"data": 1},
            {"data": "test"},
            {"data": {"test": "test"}},
            1,
            {"test": "test"},
        ],
    },
    # DOMAINS LIST
    {
        "obj": {"type": "list", "composed": (str,)},
        "class": faraday_domains_list.FaradayDomainsListSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {
                        "data": ["domain.com", "testdata.com"],
                        "value": ["domain.com", "testdata.com"],
                    }
                ],
            },
            "ser": {
                "fields": [
                    {
                        "data": ["domain.com", "testdata.com"],
                        "value": ["domain.com", "testdata.com"],
                    }
                ],
            },
        },
        "invalid": [
            "test",
            {"data": 1},
            {"data": "test"},
            {"data": {"test": "test"}},
            1,
            {"test": "test"},
            ["www.google.com", "https://thisisaweb.com", "test_data.com"],
        ],
    },
    # RANGE
    {
        "obj": {"type": "range"},
        "class": faraday_int_range.FaradayRangeSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": "1-4", "value": [1, 2, 3, 4]},
                    {"data": [4, 5, 6, 7], "value": [4, 5, 6, 7]},
                ],
            },
            "ser": {
                "fields": [{"data": [1, 2, 3, 4], "value": "1-4"}],
            },
        },
        "invalid": [
            "test",
            {"data": "6-4"},
            {"data": "test"},
            {"data": 1},
            {"data": 1 - 4},
            {"data": [1, 2, "Test", 4]},
            "6-4",
            1,
            1 - 4,
            [1, 2, "Test", 4],
        ],
    },
    # IP
    {
        "obj": {"type": "ip"},
        "class": faraday_ip.FaradayIPSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {
                        "data": "192.168.0.1",
                        "value": IPv4Address("192.168.0.1"),
                    },
                    {
                        "data": "2001:db8:0:0:0:0:2:1",
                        "value": IPv6Address("2001:db8:0:0:0:0:2:1"),
                    },
                    {
                        "data": "2001:db8::2:1",
                        "value": IPv6Address("2001:db8:0:0:0:0:2:1"),
                    },
                ],
            },
            "ser": {
                "fields": [
                    {
                        "data": IPv4Address("192.168.0.1"),
                        "value": "192.168.0.1",
                    },
                    {
                        "data": IPv6Address("2001:db8:0:0:0:0:2:1"),
                        "value": "2001:db8::2:1",
                    },
                ],
            },
        },
        "invalid": [
            "test",
            {"data": "192.168..1"},
            {"data": "test"},
            {"data": [192, 168, 0, 1]},
            "192.168..1",
            [192, 168, 0, 1],
        ],
    },
    # Float
    {
        "obj": {"type": "float"},
        "class": faraday_float.FaradayFloatSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": 1.5, "value": 1.5},
                    {"data": "1.5", "value": 1.5},
                    {"data": "1", "value": 1.0},
                ],
            },
            "ser": {
                "fields": [
                    {"data": 1.5, "value": 1.5},
                    {"data": "1.5", "value": 1.5},
                    {"data": "1", "value": 1.0},
                ],
            },
        },
        "invalid": ["test", {"data": "text"}],
    },
    # URL
    {
        "obj": {"type": "url"},
        "class": faraday_url.FaradayUrlSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": "http://test.com", "value": "http://test.com"},
                    {"data": "ftp://test.com.ar", "value": "ftp://test.com.ar"},
                    {"data": "https://mail.test.eu/test.php", "value": "https://mail.test.eu/test.php"},
                ],
            },
            "ser": {
                "fields": [
                    {"data": "http://test.com", "value": "http://test.com"},
                    {"data": "ftp://test.com.ar", "value": "ftp://test.com.ar"},
                    {"data": "https://mail.test.eu/test.php", "value": "https://mail.test.eu/test.php"},
                ],
            },
        },
        "invalid": [
            "www.google.com",
            "google.com",
            "localhost",
            "192.168.0.1",
            "test://www.google.com",
        ],
    },
    # PASSWORD
    {
        "obj": {"type": "password"},
        "class": faraday_password.FaradayPasswordSchema(),
        "valid": {
            "deser": {
                "fields": [
                    {"data": "test_password", "value": "test_password"},
                    {"data": "another_test_password", "value": "another_test_password"},
                    {"data": "a" * 256, "value": "a" * 256},  # Max length is 256
                ],
            },
            "ser": {
                "fields": [
                    {"data": "test_password", "value": "test_password"},
                    {"data": "another_test_password", "value": "another_test_password"},
                    {"data": "a" * 256, "value": "a" * 256},  # Max length is 256
                ],
            },
        },
        "invalid": [{"data": 12345}, {"data": ["test", "password"]}, "a" * 257],
    },
]


@pytest.mark.parametrize("case", indentify_dict)
def test_indentify_type(case):
    # In base of obj, it should recognize the class
    assert isinstance(case["class"], type(DATA_TYPE[case["obj"]["type"]]))


@pytest.mark.parametrize("case", indentify_dict)
def test_to_object(case):
    assert case["class"].to_obj() == case["obj"]["type"]


# Here goes an import, or an example list
@pytest.mark.parametrize("field", field_dict)
def test_deserialize(field):
    fields = field["valid"]["deser"]["fields"]
    if field["obj"]["type"] == "list":
        field["class"]._composed_list = field["obj"]["composed"]
    for entry in fields:
        value = entry["value"]
        data = entry["data"]
        assert deserialize_param(field["class"], data) == value


@pytest.mark.parametrize("field", field_dict)
def test_serialize(field):
    fields = field["valid"]["ser"]["fields"]
    if field["obj"]["type"] == "list":
        field["class"]._composed_list = field["obj"]["composed"]
    for entry in fields:
        value = entry["value"]
        data = entry["data"]
        assert serialize_param(field["class"], data) == value


@pytest.mark.parametrize("field", field_dict)
def test_invalid_data(field):
    fields = field["invalid"]
    if field["obj"]["type"] == "list":
        field["class"]._composed_list = field["obj"]["composed"]
    for entry in fields:
        assert type_validate(field["class"], entry)


def test_OR_valid():
    # Range is the only valid type here
    _type = ["integer", "ip", "range", "float"]
    _data = "2-7"
    _expected = [2, 3, 4, 5, 6, 7]
    assert deserialize_param(_type, _data) == _expected


def test_OR_invalid():
    _type = ["integer", "ip", "range", "float"]
    _data = ["test"]
    errors = type_validate(_type, _data)
    assert errors


@pytest.mark.parametrize("type", ["test", "ipp", Schema()])
def test_invalid_data_type(type):
    with pytest.raises(ValidationError, match="Invalid Data Type"):
        type_validate(type, "test")


def test_text_is_drawn_as_string():
    # The front relies on `base` to pick the input widget
    text = DATA_TYPE["text"].type()
    assert text.class_name == "text"
    assert text.base == "string"


def test_string_and_text_length_limits():
    assert type_validate(DATA_TYPE["string"], "a" * 256) == {}
    assert type_validate(DATA_TYPE["string"], "a" * 257)
    assert type_validate(DATA_TYPE["text"], "a" * 8192) == {}
    assert type_validate(DATA_TYPE["text"], "a" * 8193)


def test_text_length_error_message():
    errors = type_validate(DATA_TYPE["text"], "a" * 8193)
    assert "Max length 8192. Your text 8193" in str(errors)
