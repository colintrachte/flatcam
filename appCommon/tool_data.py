from copy import deepcopy


def merge_tool_with_defaults(default_data, tool):
    """Return a database tool with missing plugin fields filled from defaults."""
    merged_tool = deepcopy(tool)
    merged_data = deepcopy(default_data)
    merged_data.update(deepcopy(tool.get('data', {})))
    merged_tool['data'] = merged_data
    return merged_tool
