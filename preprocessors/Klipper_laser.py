from preprocessors.default_laser import default_laser


class Klipper_laser(default_laser):  # noqa: N801
    """Laser-only output for Klipper configurations that provide M3/M4/M5 macros."""

    @staticmethod
    def _macro(code):
        normalized = str(code).strip().upper()
        return {'M03': 'M3', 'M04': 'M4', 'M05': 'M5'}.get(normalized, normalized)

    def start_code(self, p):
        if str(p.units).upper() != 'MM':
            raise ValueError('The Klipper laser preprocessor supports metric (MM) projects only.')
        return ''

    def lift_code(self, p):
        if float(p.laser_min_power) > 0.0:
            power = self.feedrate_format % (p.fr_decimals, p.laser_min_power)
            return f'{self._macro(p.laser_on_code)} S{power} (laser OFF)\n'
        return 'M5'

    def down_code(self, p):
        if p.spindlespeed:
            power = self.feedrate_format % (p.fr_decimals, p.spindlespeed)
            return f'{self._macro(p.laser_on_code)} S{power}'
        return self._macro(p.laser_on_code)

    def rapid_code(self, p):
        feedrate = self.feedrate_format % (p.fr_decimals, p.feedrate_rapid)
        return f'G1 F{feedrate}\nG1 {self.position_code(p)}'

    def linear_code(self, p):
        return 'G1 ' + self.position_code(p)

    def feedrate_code(self, p):
        return 'G1 F' + str(self.feedrate_format % (p.fr_decimals, p.feedrate))

    def z_feedrate_code(self, p):
        return 'G1 F' + str(self.feedrate_format % (p.fr_decimals, p.z_feedrate))

    def spindle_code(self, p):
        return self.down_code(p)

    def spindle_stop_code(self, _p):
        return 'M5'
