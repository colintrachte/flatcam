def resolve_gcode_bookends(options, preamble=None, postamble=None):
    """Resolve omitted bookends without replacing intentionally empty values."""
    resolved_preamble = options['cncjob_prepend'] if preamble is None else preamble
    resolved_postamble = options['cncjob_append'] if postamble is None else postamble
    return resolved_preamble, resolved_postamble
