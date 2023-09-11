from typing import List, NamedTuple

from pydantic import create_model


def generate_dynamic_schema(base_schema, **fields):
    """
    Generate a dynamic Pydantic schema based on a base schema and additional fields.

    :param base_schema: The base schema to inherit from.
    :type base_schema: type(BaseModel)
    :param **fields: Additional fields to include in the schema.
    :type **fields: Any
    :return: The dynamically generated schema.
    :rtype: type(BaseModel)
    """
    schema = create_model("CustomSchema", **fields, __base__=base_schema)
    return schema


def inject_new_fields(fields: dict, orm_object):
    """
    Inject new fields into an ORM object.

    :param fields: Dictionary of new fields to be injected.
    :type fields: Dict[str, Any]
    :param orm_object: The ORM object to inject the new fields into.
    :type orm_object: Any
    :return: The modified object with the new fields injected.
    :rtype: Dict[str, Any]
    """
    model_object = dict(orm_object)
    for key, value in fields.items():
        model_object[key] = value
    return model_object


class FieldAttribute(NamedTuple):
    """
    Represents a field attribute.
    :param method: The name of the method associated with the field attribute.
    :type method: Union[str, None]
    :param fields: List of fields associated with the attribute.
    :type fields: List
    """

    method: str
    fields: list


def new_fields(field_attr: List[FieldAttribute], orm_object):
    """
    Process a list of field attributes and map the corresponding data to
    custom fields in an ORM object.

    :param field_attr: List of field attributes to process.
    :type field_attr: List[FieldAttribute]
    :param orm_object: The ORM object to map the data to.
    :type orm_object: Any
    :return: A dictionary containing the custom fields and their mapped data.
    :rtype: Dict[str, Any]
    """
    print("new fields")
    custom_fields = {}
    for attr in field_attr:
        attr_result = orm_object.get(attr.method)()
        map_data_to_field(
            custom_fields=custom_fields, data=attr_result, fields=attr.fields
        )
    return custom_fields


def map_data_to_field(data: dict, fields: list, custom_fields: dict):
    """
    Map the data to the specified fields in a custom_fields dictionary.

    :param data: The data to be mapped.
    :type data: Dict[str, Any]
    :param fields: The list of fields to map the data to.
    :type fields: List[str]
    :param custom_fields: The dictionary to store the mapped data.
    :type custom_fields: Dict[str, List[Any]]
    """
    for key in fields:
        value = getattr(data, key, "null")
        if value == "null":
            value = data.get(key) if isinstance(data, dict) else data
        custom_fields[key] = value


def exclude_fields(fields: List[str]):
    """
    Generate a dictionary with field names as keys and exclusion flag set to True.

    :param fields: The list of field names to exclude.
    :type fields: List[str]
    :return: A dictionary with field names as keys and exclusion flag set to True.
    :rtype: Dict[str, Dict[str, bool]]
    """
    return {field: {"exclude": True} for field in fields}
