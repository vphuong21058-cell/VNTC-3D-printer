# Measures how low the mounted nozzle hangs: it presses a small switch beside the bed.
# Part of VNTC I. install.sh copies this file to ~/klipper/klippy/extras/.
# Built on Klipper's own homing and probe helpers. License: GPL-3.0
from . import probe

class VNTCTouch:
    def __init__(self, config):
        self.printer = config.get_printer()
        ppins = self.printer.lookup_object('pins')
        self.endstop = ppins.setup_pin('endstop', config.get('pin'))
        probe.LookupZSteppers(config, self.endstop.add_stepper)
        self.speed = config.getfloat('speed', 2., above=0., maxval=5.)
        self.lift_speed = config.getfloat('lift_speed', 10., above=0.)
        self.samples = config.getint('samples', 3, minval=2, maxval=10)
        self.retract = config.getfloat('retract', 1.5, above=0.5)
        self.tolerance = config.getfloat('tolerance', 0.02, above=0.)
        self.last_z = 0.
        gcode = self.printer.lookup_object('gcode')
        gcode.register_command('VNTC_TOUCH', self.cmd_VNTC_TOUCH,
                               desc="Press the nozzle on the switch, from Z=FROM to TO at most")
    def get_status(self, eventtime):
        return {'last_z': self.last_z}
    def _lift(self, toolhead, z):
        toolhead.manual_move([None, None, z], self.lift_speed)
    def cmd_VNTC_TOUCH(self, gcmd):
        # both are heights of the machine itself, without tool offset or bed map
        start, end = gcmd.get_float('FROM'), gcmd.get_float('TO')
        toolhead = self.printer.lookup_object('toolhead')
        homing = self.printer.lookup_object('homing')
        now = self.printer.get_reactor().monotonic()
        if 'z' not in toolhead.get_status(now)['homed_axes']:
            raise gcmd.error("Home the printer first")
        if end >= start:
            raise gcmd.error("TO must be lower than FROM")
        found, z = [], start
        for i in range(self.samples):
            self._lift(toolhead, z)
            toolhead.wait_moves()
            if self.endstop.query_endstop(toolhead.get_last_move_time()):
                self._lift(toolhead, start + 5.)
                raise gcmd.error("The nozzle switch is already open: check its pin, spring and wire")
            pos = toolhead.get_position()
            pos[2] = end
            try:
                hit = homing.probing_move(self.endstop, pos, self.speed)
            except self.printer.command_error as e:
                if self.printer.is_shutdown():
                    raise
                self._lift(toolhead, start + 5.)
                raise gcmd.error("The nozzle did not find its switch: %s" % (e,))
            found.append(hit[2])
            z = min(start, hit[2] + self.retract)
        self._lift(toolhead, start + 5.)
        if max(found) - min(found) > self.tolerance:
            raise gcmd.error("The nozzle touches differ by %.3f mm. Clean the nozzle and the pin."
                             % (max(found) - min(found),))
        self.last_z = sorted(found)[len(found) // 2]
        gcmd.respond_info("Nozzle touch at Z %.3f" % (self.last_z,))

def load_config(config):
    return VNTCTouch(config)
