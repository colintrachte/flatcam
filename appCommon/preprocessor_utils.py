def laser_preprocessor_name(configured_name):
    """Choose the laser counterpart of the configured geometry preprocessor."""
    name = str(configured_name)
    lowered = name.lower()
    if 'laser' in lowered:
        return name
    if lowered == 'klipper':
        return 'Klipper_laser'
    return 'default_laser'
