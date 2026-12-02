import esphome.codegen as cg
import esphome.config_validation as cv
from esphome import automation
from esphome.components import (
    binary_sensor,
    button,
    i2c,
    number,
    select,
    sensor,
    switch,
    text_sensor,
)
from esphome.const import (
    CONF_ID,
    DEVICE_CLASS_BATTERY_CHARGING,
    DEVICE_CLASS_CURRENT,
    DEVICE_CLASS_POWER,
    DEVICE_CLASS_TEMPERATURE,
    DEVICE_CLASS_VOLTAGE,
    ENTITY_CATEGORY_CONFIG,
    ENTITY_CATEGORY_DIAGNOSTIC,
    ICON_FLASH,
    ICON_THERMOMETER,
    STATE_CLASS_MEASUREMENT,
    STATE_CLASS_TOTAL_INCREASING,
    UNIT_CELSIUS,
    UNIT_VOLT,
)

DEPENDENCIES = ["i2c"]
AUTO_LOAD = [
    "sensor",
    "binary_sensor",
    "text_sensor",
    "switch",
    "number",
    "button",
    "select",
]

UNIT_MILLIAMPERE = "mA"

# Component-level options
CONF_BATTERY_CAPACITY = "battery_capacity"
CONF_MAX_CHARGE_CURRENT = "max_charge_current"
CONF_CHEMISTRY = "chemistry"
CONF_CELL_COUNT = "cell_count"
CONF_CELL_VOLTAGE = "cell_voltage"
CONF_DEFAULT_CHARGE_CURRENT = "default_charge_current"
CONF_SHIP_FET_PRESENT = "ship_fet_present"
CONF_SHIP_FET_ACTION_DELAY = "ship_fet_action_delay"
CONF_BATTERY_OCP = "battery_ocp"
CONF_WATCHDOG = "watchdog"
CONF_REGISTER_CHECK = "register_check"
REGISTER_CHECK_OPTIONS = {"off": 0, "watch": 1, "enforce": 2}
CONF_TS_RESISTOR_UPPER = "ts_resistor_upper"
CONF_TS_RESISTOR_LOWER = "ts_resistor_lower"
CONF_TS_NOMINAL_RESISTANCE = "ts_nominal_resistance"
CONF_TS_BETA = "ts_beta"
CONF_TS_IGNORE = "ts_ignore"
CONF_TS_WARM_TEMPERATURE = "ts_warm_temperature"
CONF_JEITA_WARM_VOLTAGE = "jeita_warm_voltage"
CONF_MAX_CHARGE_TEMPERATURE = "max_charge_temperature"
CONF_AUTO_INPUT_DETECTION = "auto_input_detection"

# Sensors
CONF_VBUS_VOLTAGE = "vbus_voltage"
CONF_VAC1_VOLTAGE = "vac1_voltage"
CONF_VAC2_VOLTAGE = "vac2_voltage"
CONF_VBAT_VOLTAGE = "vbat_voltage"
CONF_VSYS_VOLTAGE = "vsys_voltage"
CONF_IBUS_CURRENT = "ibus_current"
CONF_IBAT_CURRENT = "ibat_current"
CONF_BATTERY_TEMPERATURE = "battery_temperature"
CONF_DIE_TEMPERATURE = "die_temperature"
CONF_REGISTER_CORRECTIONS = "register_corrections"
CONF_UNEXPECTED_CORRECTIONS = "unexpected_corrections"

# Binary sensors
CONF_VBUS_PRESENT = "vbus_present"
CONF_VAC1_PRESENT = "vac1_present"
CONF_VAC2_PRESENT = "vac2_present"
CONF_POWER_GOOD = "power_good"
CONF_CHARGING = "charging"
CONF_BATTERY_PRESENT = "battery_present"
CONF_THERMAL_REGULATION = "thermal_regulation"
CONF_POOR_SOURCE = "poor_source"
CONF_WATCHDOG_EXPIRED = "watchdog_expired"
CONF_TS_STATUS = "ts_status"
CONF_LAST_CORRECTION = "last_correction"
CONF_VSYS_REGULATION = "vsys_regulation"

# Text sensors
CONF_CHARGE_STATUS = "charge_status"
CONF_INPUT_SOURCE = "input_source"
CONF_CHARGER_FAULT = "charger_fault"

# Switches
CONF_ENABLE_CHARGING = "enable_charging"
CONF_ENABLE_HIZ = "enable_hiz"
CONF_INPUT_SELECTION = "input_selection"
CONF_ACTIVE_INPUT = "active_input"
INPUT_SELECTION_OPTIONS = ["Auto", "Force USB", "Force Solar", "Off"]
CONF_ENABLE_MPPT = "enable_mppt"
CONF_ENABLE_STAT_LED = "enable_stat_led"
CONF_ENABLE_ACDRV1 = "enable_acdrv1"
CONF_ENABLE_ACDRV2 = "enable_acdrv2"
CONF_ENABLE_ICO = "enable_ico"
CONF_ADC_OFF_IN_SLEEP = "adc_off_in_sleep"
CONF_ADC_OFF_BEFORE_SLEEP = "adc_off_before_sleep"

# Numbers
CONF_CHARGE_CURRENT = "charge_current"
CONF_CHARGE_VOLTAGE = "charge_voltage"
CONF_INPUT_CURRENT_LIMIT = "input_current_limit"
CONF_VINDPM = "vindpm"
CONF_MIN_SYSTEM_VOLTAGE = "min_system_voltage"
CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE = "lifepo4_min_system_voltage"

# Buttons
CONF_SHIP_MODE = "ship_mode"
CONF_SHUTDOWN = "shutdown"
CONF_POWER_CYCLE = "power_cycle"
CONF_RESET_REGISTERS = "reset_registers"
CONF_CLEAR_INTERRUPTS = "clear_interrupts"

# Selects
CONF_MPPT_VOC_RATIO = "mppt_voc_ratio"
CONF_MPPT_VOC_DELAY = "mppt_voc_delay"
CONF_MPPT_VOC_RATE = "mppt_voc_rate"

# Option lists are index-ordered to match the REG15 field encodings.
VOC_RATIO_OPTIONS = [
    "0.5625",
    "0.625",
    "0.6875",
    "0.75",
    "0.8125",
    "0.875",
    "0.9375",
    "1.0",
]
VOC_DELAY_OPTIONS = ["50ms", "300ms", "2s", "5s"]
VOC_RATE_OPTIONS = ["30s", "2min", "10min", "30min"]

# JEITA_VSET codes (REG17 bits 7:5) by name.
JEITA_WARM_VOLTAGE = {
    "suspend": 0,
    "-800mv": 1,
    "-600mv": 2,
    "-400mv": 3,
    "-300mv": 4,
    "-200mv": 5,
    "-100mv": 6,
    "unchanged": 7,
}

# Per-cell charge voltage for each supported chemistry, in volts. The charge
# voltage is derived from this rather than exposed as a control, because
# charging a LiFePO4 cell at the 4.2 V the PROG pin selects damages it, and a
# limit that protects the cell should not be something anyone can drag.
CHEMISTRY_CELL_VOLTAGE = {
    "lifepo4": 3.65,
    "li_ion": 4.20,
    "li_ion_4_35": 4.35,
    "li_ion_4_40": 4.40,
    # Takes cell_voltage instead, for a pack none of the above describes.
    "custom": None,
}

# WATCHDOG_2:0 encodings from REG10.
WATCHDOG_OPTIONS = {
    "disabled": 0,
    "0.5s": 1,
    "1s": 2,
    "2s": 3,
    "20s": 4,
    "40s": 5,
    "80s": 6,
    "160s": 7,
}

bq25798_ns = cg.esphome_ns.namespace("bq25798")
BQ25798Component = bq25798_ns.class_(
    "BQ25798Component", cg.PollingComponent, i2c.I2CDevice
)

BQ25798ChargingSwitch = bq25798_ns.class_("BQ25798ChargingSwitch", switch.Switch, cg.Component)
BQ25798HizSwitch = bq25798_ns.class_("BQ25798HizSwitch", switch.Switch, cg.Component)
BQ25798InputSelect = bq25798_ns.class_("BQ25798InputSelect", select.Select, cg.Component)
BQ25798MpptSwitch = bq25798_ns.class_("BQ25798MpptSwitch", switch.Switch, cg.Component)
BQ25798StatLedSwitch = bq25798_ns.class_("BQ25798StatLedSwitch", switch.Switch, cg.Component)
BQ25798Acdrv1Switch = bq25798_ns.class_("BQ25798Acdrv1Switch", switch.Switch, cg.Component)
BQ25798Acdrv2Switch = bq25798_ns.class_("BQ25798Acdrv2Switch", switch.Switch, cg.Component)
BQ25798IcoSwitch = bq25798_ns.class_("BQ25798IcoSwitch", switch.Switch, cg.Component)
BQ25798AdcSleepSwitch = bq25798_ns.class_("BQ25798AdcSleepSwitch", switch.Switch, cg.Component)

BQ25798ChargeCurrentNumber = bq25798_ns.class_("BQ25798ChargeCurrentNumber", number.Number, cg.Component)
BQ25798ChargeVoltageNumber = bq25798_ns.class_("BQ25798ChargeVoltageNumber", number.Number, cg.Component)
BQ25798InputCurrentNumber = bq25798_ns.class_("BQ25798InputCurrentNumber", number.Number, cg.Component)
BQ25798VindpmNumber = bq25798_ns.class_("BQ25798VindpmNumber", number.Number, cg.Component)
BQ25798MinSysVoltageNumber = bq25798_ns.class_("BQ25798MinSysVoltageNumber", number.Number, cg.Component)

BQ25798ShipModeButton = bq25798_ns.class_("BQ25798ShipModeButton", button.Button, cg.Component)
BQ25798ShutdownButton = bq25798_ns.class_("BQ25798ShutdownButton", button.Button, cg.Component)
BQ25798PowerCycleButton = bq25798_ns.class_("BQ25798PowerCycleButton", button.Button, cg.Component)
BQ25798ResetButton = bq25798_ns.class_("BQ25798ResetButton", button.Button, cg.Component)
BQ25798ClearInterruptsButton = bq25798_ns.class_("BQ25798ClearInterruptsButton", button.Button, cg.Component)
ClearInterruptsAction = bq25798_ns.class_("ClearInterruptsAction", automation.Action)
ConfigureBatteryAction = bq25798_ns.class_("ConfigureBatteryAction", automation.Action)

BQ25798VocRatioSelect = bq25798_ns.class_("BQ25798VocRatioSelect", select.Select, cg.Component)
BQ25798VocDelaySelect = bq25798_ns.class_("BQ25798VocDelaySelect", select.Select, cg.Component)
BQ25798VocRateSelect = bq25798_ns.class_("BQ25798VocRateSelect", select.Select, cg.Component)


def _voltage_sensor():
    return sensor.sensor_schema(
        unit_of_measurement=UNIT_VOLT,
        accuracy_decimals=3,
        device_class=DEVICE_CLASS_VOLTAGE,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    )


def _current_sensor():
    return sensor.sensor_schema(
        unit_of_measurement=UNIT_MILLIAMPERE,
        accuracy_decimals=0,
        device_class=DEVICE_CLASS_CURRENT,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    )


def _temperature_sensor():
    return sensor.sensor_schema(
        unit_of_measurement=UNIT_CELSIUS,
        icon=ICON_THERMOMETER,
        accuracy_decimals=1,
        device_class=DEVICE_CLASS_TEMPERATURE,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    )


def _counter_sensor():
    return sensor.sensor_schema(
        accuracy_decimals=0,
        icon="mdi:counter",
        state_class=STATE_CLASS_TOTAL_INCREASING,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    )


def _number(cls, unit, min_value, max_value, step):
    return number.number_schema(
        cls,
        unit_of_measurement=unit,
        entity_category=ENTITY_CATEGORY_CONFIG,
    ).extend(
        {
            cv.Optional("min_value", default=min_value): cv.float_,
            (
                cv.Optional("max_value", default=max_value)
                if max_value is not None
                else cv.Optional("max_value")
            ): cv.float_,
            cv.Optional("step", default=step): cv.float_,
        }
    )


def _validate_chemistry(config):
    """The charge voltage limit comes from the chemistry, and from nothing
    else. Allowing a control entity to move it as well would defeat the point
    of deriving it."""
    chemistry = config.get(CONF_CHEMISTRY)

    if chemistry == "custom" and CONF_CELL_VOLTAGE not in config:
        raise cv.Invalid(
            f"'{CONF_CHEMISTRY}: custom' needs '{CONF_CELL_VOLTAGE}' to say what the "
            f"cell charges to"
        )
    if chemistry is not None and chemistry != "custom" and CONF_CELL_VOLTAGE in config:
        raise cv.Invalid(
            f"'{CONF_CELL_VOLTAGE}' only applies to '{CONF_CHEMISTRY}: custom'; "
            f"'{chemistry}' already defines it"
        )
    if chemistry is not None and CONF_CHARGE_VOLTAGE in config:
        raise cv.Invalid(
            f"'{CONF_CHARGE_VOLTAGE}' exposes the charge voltage limit as an adjustable "
            f"control, which would let it be moved away from the value '{CONF_CHEMISTRY}' "
            f"sets. Use one or the other."
        )
    if chemistry is None and CONF_CHARGE_VOLTAGE not in config:
        raise cv.Invalid(
            f"Set '{CONF_CHEMISTRY}' so the charge voltage limit matches the cell. The "
            f"charger powers up at the PROG pin's default, which for a 1s pack is 4.2 V "
            f"and would damage a LiFePO4 cell."
        )
    return config


def _validate_ship_fet(config):
    """The IC locks SDRV_CTRL at 00 unless SFET_PRESENT is set, so these
    buttons would be controls that quietly do nothing."""
    if config[CONF_SHIP_FET_PRESENT]:
        return config
    present = [
        key
        for key in (CONF_SHIP_MODE, CONF_SHUTDOWN, CONF_POWER_CYCLE)
        if key in config
    ]
    if present:
        raise cv.Invalid(
            f"{', '.join(present)} drive SDRV_CTRL, which the charger locks at 00 unless "
            f"'{CONF_SHIP_FET_PRESENT}' is true. Set it if a ship FET is populated on SDRV, "
            f"or remove these controls."
        )
    return config


def _validate_ts_network(config):
    """The battery temperature is derived from the TS divider, so the divider
    has to be described before the sensor can mean anything. TS_IGNORE is
    independent of that: it stops the charger acting on the reading, not the
    ADC from producing one."""
    if CONF_BATTERY_TEMPERATURE in config:
        missing = [
            key
            for key in (CONF_TS_RESISTOR_UPPER, CONF_TS_RESISTOR_LOWER)
            if key not in config
        ]
        if missing:
            raise cv.Invalid(
                f"'{CONF_BATTERY_TEMPERATURE}' needs {' and '.join(missing)} so the "
                f"TS pin reading can be converted to a temperature"
            )
    return config


def _validate_adc_sleep(config):
    """With the switch declared, the switch decides (its restore_mode, default on). A false adc_off_before_sleep next to
    it would be overridden at boot, so the two are not allowed to disagree."""
    if CONF_ADC_OFF_IN_SLEEP in config and not config[CONF_ADC_OFF_BEFORE_SLEEP]:
        raise cv.Invalid(
            f"'{CONF_ADC_OFF_BEFORE_SLEEP}: false' has no effect when '{CONF_ADC_OFF_IN_SLEEP}' is declared. "
            f"Set restore_mode: ALWAYS_OFF on the switch instead, or drop the switch"
        )
    return config


def _validate_min_system_voltage(config):
    """Above the pack voltage the charger holds the system rail at the minimum system voltage and charges the pack
    through the battery FET in linear mode, which is heat. The driver limits it to 3.5 V per cell (the charger's own
    default for one cell), so the slider stops there and a larger max_value is refused."""
    ceiling = 3.5 * config[CONF_CELL_COUNT]
    lifepo4 = config.get(CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE)
    if lifepo4 is not None and CONF_CHEMISTRY not in config:
        raise cv.Invalid(
            f"'{CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE}' needs '{CONF_CHEMISTRY}': the driver only knows the pack is LiFePO4 "
            f"once the chemistry is set, and until then it writes the 3.5 V per cell default"
        )
    if lifepo4 is not None and lifepo4 > ceiling:
        raise cv.Invalid(
            f"'{CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE}' cannot be above {ceiling} V for {config[CONF_CELL_COUNT]} cell(s)"
        )
    entry = config.get(CONF_MIN_SYSTEM_VOLTAGE)
    if entry is None:
        return config
    if entry.get("max_value", ceiling) > ceiling:
        raise cv.Invalid(
            f"'{CONF_MIN_SYSTEM_VOLTAGE}' max_value cannot be above {ceiling} V for {config[CONF_CELL_COUNT]} cell(s) "
            f"(3.5 V per cell): a higher minimum system voltage overheats the charger path"
        )
    entry.setdefault("max_value", ceiling)
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(BQ25798Component),
            # Used to derive the charge-termination current as C/10.
            cv.Optional(CONF_BATTERY_CAPACITY): cv.int_range(min=1, max=20000),
            # Hard ceiling on every charge-current write. Set this to match
            # the board's copper rating, not the IC's 5 A capability.
            cv.Optional(CONF_MAX_CHARGE_CURRENT, default=5000): cv.int_range(
                min=50, max=5000
            ),
            # Ship / shutdown / power-cycle are locked out by the IC unless an
            # external ship FET is populated on SDRV.
            # The cell chemistry, from which the charge voltage limit is
            # derived and written at boot (and after any watchdog or register
            # reset). The PROG pin powers a 1s pack up at 4.2 V, which would
            # damage a LiFePO4 cell, so declaring the chemistry is how that
            # limit gets set -- not a slider someone has to remember.
            cv.Optional(CONF_CHEMISTRY): cv.one_of(
                *CHEMISTRY_CELL_VOLTAGE, lower=True
            ),
            cv.Optional(CONF_CELL_COUNT, default=1): cv.int_range(min=1, max=4),
            # Per-cell charge voltage, for chemistry: custom only.
            cv.Optional(CONF_CELL_VOLTAGE): cv.float_range(min=3.0, max=4.7),
            cv.Optional(CONF_DEFAULT_CHARGE_CURRENT): cv.int_range(min=50, max=5000),
            cv.Optional(CONF_SHIP_FET_PRESENT, default=False): cv.boolean,
            # The charger waits ~10 s before acting on SDRV_CTRL by default.
            cv.Optional(CONF_SHIP_FET_ACTION_DELAY, default=True): cv.boolean,
            # EN_BATOC. Fixed ~9.3 A threshold, so this is a short-circuit
            # backstop rather than copper protection.
            cv.Optional(CONF_BATTERY_OCP, default=False): cv.boolean,
            cv.Optional(CONF_WATCHDOG, default="disabled"): cv.one_of(
                *WATCHDOG_OPTIONS, lower=True
            ),
            # Every few seconds the charger's control registers are read back and compared with what the
            # host last asked for. "watch" logs a difference and counts it but changes nothing, "enforce"
            # also writes the value back, "off" skips the check. See docs/bq25798-register-behaviour.md.
            cv.Optional(CONF_REGISTER_CHECK, default="watch"): cv.one_of(
                *REGISTER_CHECK_OPTIONS, lower=True
            ),
            cv.Optional(CONF_TS_RESISTOR_UPPER): cv.resistance,
            cv.Optional(CONF_TS_RESISTOR_LOWER): cv.resistance,
            cv.Optional(CONF_TS_NOMINAL_RESISTANCE, default="10kOhm"): cv.resistance,
            cv.Optional(CONF_TS_BETA, default=3435.0): cv.float_,
            # TS_IGNORE. Charges regardless of what the TS pin reads, which is
            # the only way a board with no thermistor fitted will charge at
            # all -- at the cost of giving up temperature qualification.
            cv.Optional(CONF_TS_IGNORE, default=False): cv.boolean,
            # TS_WARM (REG18): where the charger's warm range (T3 to T5) starts, in degC. The chip's default is 45.
            cv.Optional(CONF_TS_WARM_TEMPERATURE): cv.one_of(40, 45, 50, 55, int=True),
            # JEITA_VSET (REG17): what the charger does with the charge voltage in the warm range. The chip's
            # default is -400mv, which puts VREG below a charged cell's voltage and trips VBAT_OVP: the converter
            # stops and the board runs from the battery. "suspend" stops charging and leaves VREG alone, and is the default
            # here for every chemistry (a lithium-ion cell at 4.2 V - 0.4 V = 3.8 V sits below a charged cell just the same).
            cv.Optional(CONF_JEITA_WARM_VOLTAGE, default="suspend"): cv.one_of(*JEITA_WARM_VOLTAGE, lower=True),
            # Firmware limit: stop charging (EN_CHG) at this battery temperature in degC and resume 2 degC below it.
            # The charger's own warm threshold only has 5 degC steps; this sits between them. Needs ts_resistor_upper
            # and ts_resistor_lower, which convert the TS reading to a temperature.
            cv.Optional(CONF_MAX_CHARGE_TEMPERATURE): cv.float_range(min=0, max=80),
            # AUTO_INDET_EN. The charger's D+/D- input detection on VBUS
            # plug-in; on by default in the chip. Turn it off when D+/D- are
            # not wired to the charger or are shared with a native USB port.
            cv.Optional(CONF_AUTO_INPUT_DETECTION, default=True): cv.boolean,
            # Write ADC_EN = 0 just before the host sleeps (deep sleep, restart or OTA). The ADC costs hundreds of
            # microamps in battery-only mode, and the REGN bias that comes with it adds more, so it is off by default
            # while asleep. Setup turns it back on at the next boot. The switch below can change this at runtime.
            cv.Optional(CONF_ADC_OFF_BEFORE_SLEEP, default=True): cv.boolean,
            # --- Sensors ---
            cv.Optional(CONF_VBUS_VOLTAGE): _voltage_sensor(),
            cv.Optional(CONF_VAC1_VOLTAGE): _voltage_sensor(),
            cv.Optional(CONF_VAC2_VOLTAGE): _voltage_sensor(),
            cv.Optional(CONF_VBAT_VOLTAGE): _voltage_sensor(),
            cv.Optional(CONF_VSYS_VOLTAGE): _voltage_sensor(),
            cv.Optional(CONF_IBUS_CURRENT): _current_sensor(),
            cv.Optional(CONF_IBAT_CURRENT): _current_sensor(),
            cv.Optional(CONF_BATTERY_TEMPERATURE): _temperature_sensor(),
            cv.Optional(CONF_DIE_TEMPERATURE): _temperature_sensor(),
            # How many times the periodic register check has found a register that did not hold
            # what the host asked for since boot. Counts in `watch` mode too.
            cv.Optional(CONF_REGISTER_CORRECTIONS): _counter_sensor(),
            # The same count without EN_MPPT and EN_HIZ, which the charger flips by itself at dawn and dusk.
            cv.Optional(CONF_UNEXPECTED_CORRECTIONS): _counter_sensor(),
            # --- Binary sensors ---
            cv.Optional(CONF_VBUS_PRESENT): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_POWER
            ),
            cv.Optional(CONF_VAC1_PRESENT): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_POWER
            ),
            cv.Optional(CONF_VAC2_PRESENT): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_POWER
            ),
            cv.Optional(CONF_POWER_GOOD): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_POWER
            ),
            cv.Optional(CONF_CHARGING): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_BATTERY_CHARGING
            ),
            cv.Optional(CONF_BATTERY_PRESENT): binary_sensor.binary_sensor_schema(
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC
            ),
            cv.Optional(CONF_THERMAL_REGULATION): binary_sensor.binary_sensor_schema(
                device_class="heat",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            # Latched flags, held on for a couple of minutes after the charger last raised them
            # because the hardware clears them on read.
            cv.Optional(CONF_POOR_SOURCE): binary_sensor.binary_sensor_schema(
                device_class="problem",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
                icon="mdi:solar-power-variant-outline",
            ),
            # On while the battery is below VSYSMIN (REG0x1E VSYS_STAT). The charger cannot run MPPT then.
            cv.Optional(CONF_VSYS_REGULATION): binary_sensor.binary_sensor_schema(
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
                icon="mdi:battery-alert-variant-outline",
            ),
            cv.Optional(CONF_WATCHDOG_EXPIRED): binary_sensor.binary_sensor_schema(
                device_class="problem",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            # --- Text sensors ---
            # The last register the check found changed: which one, what it read and what was wanted.
            cv.Optional(CONF_LAST_CORRECTION): text_sensor.text_sensor_schema(
                icon="mdi:wrench-clock",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_TS_STATUS): text_sensor.text_sensor_schema(
                icon="mdi:thermometer-alert",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_CHARGE_STATUS): text_sensor.text_sensor_schema(
                icon="mdi:battery-charging",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_INPUT_SOURCE): text_sensor.text_sensor_schema(
                icon="mdi:power-plug",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_ACTIVE_INPUT): text_sensor.text_sensor_schema(
                icon="mdi:power-plug",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_CHARGER_FAULT): text_sensor.text_sensor_schema(
                icon="mdi:alert-circle-outline",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            # --- Switches ---
            # Keeps the user's choice across reboots and power loss; a new board starts with charging off, so a pack is
            # not charged before the cell type has been set.
            cv.Optional(CONF_ENABLE_CHARGING): switch.switch_schema(
                BQ25798ChargingSwitch,
                icon=ICON_FLASH,
                entity_category=ENTITY_CATEGORY_CONFIG,
                default_restore_mode="RESTORE_DEFAULT_OFF",
            ),
            cv.Optional(CONF_ENABLE_HIZ): switch.switch_schema(
                BQ25798HizSwitch,
                icon="mdi:power-plug-off",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_ENABLE_MPPT): switch.switch_schema(
                BQ25798MpptSwitch,
                icon="mdi:solar-power",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_ENABLE_STAT_LED): switch.switch_schema(
                BQ25798StatLedSwitch,
                icon="mdi:led-on",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_ENABLE_ACDRV1): switch.switch_schema(
                BQ25798Acdrv1Switch,
                icon="mdi:electric-switch",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_ENABLE_ACDRV2): switch.switch_schema(
                BQ25798Acdrv2Switch,
                icon="mdi:electric-switch",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_ENABLE_ICO): switch.switch_schema(
                BQ25798IcoSwitch,
                icon="mdi:tune",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            # Runtime control for adc_off_before_sleep. Its state is restored across reboots and deep sleep and
            # starts on. Set restore_mode: ALWAYS_OFF to keep the ADC running while asleep.
            cv.Optional(CONF_ADC_OFF_IN_SLEEP): switch.switch_schema(
                BQ25798AdcSleepSwitch,
                icon="mdi:sleep",
                entity_category=ENTITY_CATEGORY_CONFIG,
                default_restore_mode="RESTORE_DEFAULT_ON",
            ),
            # --- Numbers ---
            cv.Optional(CONF_CHARGE_CURRENT): _number(
                BQ25798ChargeCurrentNumber, UNIT_MILLIAMPERE, 50, 5000, 10
            ),
            cv.Optional(CONF_CHARGE_VOLTAGE): _number(
                BQ25798ChargeVoltageNumber, UNIT_VOLT, 3.0, 18.8, 0.01
            ),
            cv.Optional(CONF_INPUT_CURRENT_LIMIT): _number(
                BQ25798InputCurrentNumber, UNIT_MILLIAMPERE, 100, 3300, 10
            ),
            cv.Optional(CONF_VINDPM): _number(
                BQ25798VindpmNumber, UNIT_VOLT, 3.6, 22.0, 0.1
            ),
            # The minimum system voltage for a LiFePO4 pack (whole pack, not per cell). The charger's 3.5 V per cell
            # default is above a LiFePO4 pack for much of its range, and MPPT cannot run below it. Written with the other
            # battery settings; the other chemistries get 3.5 V per cell. A value set from the number entity is kept in
            # flash and used instead until the chemistry is changed. Left out, the charger's register is not touched.
            cv.Optional(CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE): cv.All(cv.voltage, cv.Range(min=2.5)),
            # max_value is filled in by _validate_min_system_voltage from the cell count.
            cv.Optional(CONF_MIN_SYSTEM_VOLTAGE): _number(
                BQ25798MinSysVoltageNumber, UNIT_VOLT, 2.5, None, 0.25
            ),
            # --- Buttons ---
            cv.Optional(CONF_SHIP_MODE): button.button_schema(
                BQ25798ShipModeButton,
                icon="mdi:power-sleep",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_SHUTDOWN): button.button_schema(
                BQ25798ShutdownButton,
                icon="mdi:power-off",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_POWER_CYCLE): button.button_schema(
                BQ25798PowerCycleButton,
                icon="mdi:restart",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_RESET_REGISTERS): button.button_schema(
                BQ25798ResetButton,
                icon="mdi:backup-restore",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_CLEAR_INTERRUPTS): button.button_schema(
                BQ25798ClearInterruptsButton,
                icon="mdi:bell-cancel",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            # --- Input selection (which port may power the board) ---
            cv.Optional(CONF_INPUT_SELECTION): select.select_schema(
                BQ25798InputSelect,
                icon="mdi:power-plug",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            # --- Selects (MPPT tuning) ---
            cv.Optional(CONF_MPPT_VOC_RATIO): select.select_schema(
                BQ25798VocRatioSelect,
                icon="mdi:percent",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_MPPT_VOC_DELAY): select.select_schema(
                BQ25798VocDelaySelect,
                icon="mdi:timer-sand",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
            cv.Optional(CONF_MPPT_VOC_RATE): select.select_schema(
                BQ25798VocRateSelect,
                icon="mdi:timer-refresh",
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
        }
    )
    .extend(cv.polling_component_schema("60s"))
    .extend(i2c.i2c_device_schema(0x6B)),
    _validate_chemistry,
    _validate_ship_fet,
    _validate_ts_network,
    _validate_adc_sleep,
    _validate_min_system_voltage,
)

SENSOR_SETTERS = {
    CONF_VBUS_VOLTAGE: "set_vbus_voltage_sensor",
    CONF_VAC1_VOLTAGE: "set_vac1_voltage_sensor",
    CONF_VAC2_VOLTAGE: "set_vac2_voltage_sensor",
    CONF_VBAT_VOLTAGE: "set_vbat_voltage_sensor",
    CONF_VSYS_VOLTAGE: "set_vsys_voltage_sensor",
    CONF_IBUS_CURRENT: "set_ibus_current_sensor",
    CONF_IBAT_CURRENT: "set_ibat_current_sensor",
    CONF_BATTERY_TEMPERATURE: "set_battery_temperature_sensor",
    CONF_DIE_TEMPERATURE: "set_die_temperature_sensor",
    CONF_REGISTER_CORRECTIONS: "set_register_corrections_sensor",
    CONF_UNEXPECTED_CORRECTIONS: "set_unexpected_corrections_sensor",
}

BINARY_SENSOR_SETTERS = {
    CONF_VBUS_PRESENT: "set_vbus_present_sensor",
    CONF_VAC1_PRESENT: "set_vac1_present_sensor",
    CONF_VAC2_PRESENT: "set_vac2_present_sensor",
    CONF_POWER_GOOD: "set_power_good_sensor",
    CONF_CHARGING: "set_charging_sensor",
    CONF_BATTERY_PRESENT: "set_battery_present_sensor",
    CONF_THERMAL_REGULATION: "set_thermal_regulation_sensor",
    CONF_POOR_SOURCE: "set_poor_source_sensor",
    CONF_WATCHDOG_EXPIRED: "set_watchdog_expired_sensor",
    CONF_VSYS_REGULATION: "set_vsys_regulation_sensor",
}

TEXT_SENSOR_SETTERS = {
    CONF_CHARGE_STATUS: "set_charge_status_text_sensor",
    CONF_INPUT_SOURCE: "set_input_source_text_sensor",
    CONF_ACTIVE_INPUT: "set_active_input_text_sensor",
    CONF_CHARGER_FAULT: "set_charger_fault_text_sensor",
    CONF_TS_STATUS: "set_ts_status_text_sensor",
    CONF_LAST_CORRECTION: "set_last_correction_text_sensor",
}

SWITCH_SETTERS = {
    CONF_ENABLE_CHARGING: "set_charging_switch",
    CONF_ENABLE_HIZ: "set_hiz_switch",
    CONF_ENABLE_MPPT: "set_mppt_switch",
    CONF_ENABLE_STAT_LED: "set_stat_led_switch",
    CONF_ENABLE_ACDRV1: "set_acdrv1_switch",
    CONF_ENABLE_ACDRV2: "set_acdrv2_switch",
    CONF_ENABLE_ICO: "set_ico_switch",
    CONF_ADC_OFF_IN_SLEEP: "set_adc_sleep_switch",
}

NUMBER_SETTERS = {
    CONF_CHARGE_CURRENT: "set_charge_current_number",
    CONF_CHARGE_VOLTAGE: "set_charge_voltage_number",
    CONF_INPUT_CURRENT_LIMIT: "set_input_current_number",
    CONF_VINDPM: "set_vindpm_number",
    CONF_MIN_SYSTEM_VOLTAGE: "set_min_sys_voltage_number",
}

BUTTON_KEYS = [
    CONF_SHIP_MODE,
    CONF_SHUTDOWN,
    CONF_POWER_CYCLE,
    CONF_RESET_REGISTERS,
    CONF_CLEAR_INTERRUPTS,
]

SELECT_SETTERS = {
    CONF_INPUT_SELECTION: ("set_input_select", INPUT_SELECTION_OPTIONS),
    CONF_MPPT_VOC_RATIO: ("set_voc_ratio_select", VOC_RATIO_OPTIONS),
    CONF_MPPT_VOC_DELAY: ("set_voc_delay_select", VOC_DELAY_OPTIONS),
    CONF_MPPT_VOC_RATE: ("set_voc_rate_select", VOC_RATE_OPTIONS),
}


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await i2c.register_i2c_device(var, config)

    if CONF_BATTERY_CAPACITY in config:
        cg.add(var.set_battery_capacity(config[CONF_BATTERY_CAPACITY]))
    cg.add(var.set_max_charge_current(config[CONF_MAX_CHARGE_CURRENT]))
    cg.add(var.set_cell_count(config[CONF_CELL_COUNT]))
    cg.add(var.set_ship_fet_present(config[CONF_SHIP_FET_PRESENT]))
    cg.add(var.set_ship_fet_action_delay(config[CONF_SHIP_FET_ACTION_DELAY]))
    cg.add(var.set_battery_ocp(config[CONF_BATTERY_OCP]))
    if CONF_CHEMISTRY in config:
        per_cell = CHEMISTRY_CELL_VOLTAGE[config[CONF_CHEMISTRY]]
        if per_cell is None:
            per_cell = config[CONF_CELL_VOLTAGE]
        cg.add(var.set_charge_voltage_limit(per_cell * config[CONF_CELL_COUNT]))
        cg.add(var.set_lifepo4(config[CONF_CHEMISTRY] == "lifepo4"))
        cg.add(var.set_chemistry_name(config[CONF_CHEMISTRY]))
    if CONF_DEFAULT_CHARGE_CURRENT in config:
        cg.add(var.set_default_charge_current(config[CONF_DEFAULT_CHARGE_CURRENT]))
    cg.add(var.set_watchdog(WATCHDOG_OPTIONS[config[CONF_WATCHDOG]]))
    cg.add(var.set_register_check(REGISTER_CHECK_OPTIONS[config[CONF_REGISTER_CHECK]]))
    cg.add(var.set_ts_ignore(config[CONF_TS_IGNORE]))
    if CONF_TS_WARM_TEMPERATURE in config:
        cg.add(var.set_ts_warm_code({40: 0, 45: 1, 50: 2, 55: 3}[config[CONF_TS_WARM_TEMPERATURE]]))
    if CONF_JEITA_WARM_VOLTAGE in config:
        cg.add(var.set_jeita_warm_code(JEITA_WARM_VOLTAGE[config[CONF_JEITA_WARM_VOLTAGE]]))
    if CONF_MAX_CHARGE_TEMPERATURE in config:
        cg.add(var.set_max_charge_temperature(config[CONF_MAX_CHARGE_TEMPERATURE]))
    cg.add(var.set_auto_input_detection(config[CONF_AUTO_INPUT_DETECTION]))
    if CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE in config:
        cg.add(var.set_lifepo4_min_system_voltage(config[CONF_LIFEPO4_MIN_SYSTEM_VOLTAGE]))
    cg.add(var.set_adc_off_before_sleep(config[CONF_ADC_OFF_BEFORE_SLEEP]))

    if CONF_TS_RESISTOR_UPPER in config:
        cg.add(
            var.set_ts_network(
                config[CONF_TS_RESISTOR_UPPER],
                config[CONF_TS_RESISTOR_LOWER],
                config[CONF_TS_NOMINAL_RESISTANCE],
                config[CONF_TS_BETA],
            )
        )

    for key, setter in SENSOR_SETTERS.items():
        if key in config:
            sens = await sensor.new_sensor(config[key])
            cg.add(getattr(var, setter)(sens))

    for key, setter in BINARY_SENSOR_SETTERS.items():
        if key in config:
            sens = await binary_sensor.new_binary_sensor(config[key])
            cg.add(getattr(var, setter)(sens))

    for key, setter in TEXT_SENSOR_SETTERS.items():
        if key in config:
            sens = await text_sensor.new_text_sensor(config[key])
            cg.add(getattr(var, setter)(sens))

    for key, setter in SWITCH_SETTERS.items():
        if key in config:
            sw = await switch.new_switch(config[key])
            await cg.register_component(sw, config[key])
            cg.add(sw.set_parent(var))
            cg.add(getattr(var, setter)(sw))

    for key, setter in NUMBER_SETTERS.items():
        if key in config:
            conf = config[key]
            num = await number.new_number(
                conf,
                min_value=conf["min_value"],
                max_value=conf["max_value"],
                step=conf["step"],
            )
            await cg.register_component(num, conf)
            cg.add(num.set_parent(var))
            cg.add(getattr(var, setter)(num))

    for key in BUTTON_KEYS:
        if key in config:
            btn = await button.new_button(config[key])
            await cg.register_component(btn, config[key])
            cg.add(btn.set_parent(var))

    for key, (setter, options) in SELECT_SETTERS.items():
        if key in config:
            sel = await select.new_select(config[key], options=options)
            await cg.register_component(sel, config[key])
            cg.add(sel.set_parent(var))
            cg.add(getattr(var, setter)(sel))


@automation.register_action(
    "bq25798.clear_interrupts",
    ClearInterruptsAction,
    cv.Schema(
        {
            cv.Required(CONF_ID): cv.use_id(BQ25798Component),
        }
    ),
    synchronous=True,
)
async def bq25798_clear_interrupts_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    return cg.new_Pvariable(action_id, template_arg, paren)


# The chemistries bq25798.configure_battery accepts at run time: every named one, but not
# "custom", which needs a voltage that only a build-time choice should supply.
RUNTIME_CHEMISTRIES = [name for name, volts in CHEMISTRY_CELL_VOLTAGE.items() if volts is not None]

CONF_CHARGE_CURRENT_MA = "charge_current"
CONF_TERMINATION_CURRENT = "termination_current"


@automation.register_action(
    "bq25798.configure_battery",
    ConfigureBatteryAction,
    cv.Schema(
        {
            cv.Required(CONF_ID): cv.use_id(BQ25798Component),
            cv.Optional(CONF_CHEMISTRY): cv.templatable(
                cv.one_of(*RUNTIME_CHEMISTRIES, lower=True)
            ),
            cv.Optional(CONF_BATTERY_CAPACITY): cv.templatable(
                cv.int_range(min=1, max=20000)
            ),
            cv.Optional(CONF_CHARGE_CURRENT_MA): cv.templatable(
                cv.int_range(min=50, max=5000)
            ),
            cv.Optional(CONF_TS_IGNORE): cv.templatable(cv.boolean),
            # Per cell, in volts. It can only lower the limit the chemistry sets: a value above it is ignored with a warning, a lower one
            # is kept (with a warning when it is more than 0.30 V under); see configure_battery in bq25798.cpp.
            cv.Optional(CONF_CELL_VOLTAGE): cv.templatable(cv.float_range(min=3.0, max=4.7)),
            # The charge-termination current in mA (40 to 1000, in steps of 40). Left out, it is the LiFePO4 minimum or C/10.
            cv.Optional(CONF_TERMINATION_CURRENT): cv.templatable(cv.int_range(min=40, max=1000)),
            # The cell's highest charging temperature in degC (30 to 53): charging is held off at it and resumed 2 degC lower, and
            # the charger's warm range is moved to the next step above it. Needs ts_resistor_upper and ts_resistor_lower.
            cv.Optional(CONF_MAX_CHARGE_TEMPERATURE): cv.templatable(cv.float_range(min=30, max=53)),
        }
    ),
    synchronous=True,
)
async def bq25798_configure_battery_to_code(config, action_id, template_arg, args):
    paren = await cg.get_variable(config[CONF_ID])
    var = cg.new_Pvariable(action_id, template_arg, paren)
    if CONF_CHEMISTRY in config:
        template_ = await cg.templatable(config[CONF_CHEMISTRY], args, cg.std_string)
        cg.add(var.set_chemistry(template_))
    if CONF_BATTERY_CAPACITY in config:
        template_ = await cg.templatable(config[CONF_BATTERY_CAPACITY], args, cg.uint16)
        cg.add(var.set_battery_capacity(template_))
    if CONF_CHARGE_CURRENT_MA in config:
        template_ = await cg.templatable(config[CONF_CHARGE_CURRENT_MA], args, cg.uint16)
        cg.add(var.set_charge_current(template_))
    if CONF_TS_IGNORE in config:
        template_ = await cg.templatable(config[CONF_TS_IGNORE], args, bool)
        cg.add(var.set_ts_ignore(template_))
    if CONF_CELL_VOLTAGE in config:
        template_ = await cg.templatable(config[CONF_CELL_VOLTAGE], args, cg.float_)
        cg.add(var.set_cell_voltage(template_))
    if CONF_TERMINATION_CURRENT in config:
        template_ = await cg.templatable(config[CONF_TERMINATION_CURRENT], args, cg.uint16)
        cg.add(var.set_termination_current(template_))
    if CONF_MAX_CHARGE_TEMPERATURE in config:
        template_ = await cg.templatable(config[CONF_MAX_CHARGE_TEMPERATURE], args, cg.float_)
        cg.add(var.set_max_charge_temperature(template_))
    return var
