from xml.etree import ElementTree as ET
from xml.dom import minidom

from settings import Operator, Color


class State:
    def __init__(
        self,
        idx: int,
        code: str,
        text: str,
        alm_group: int,
        alm_class: int,
        operator: Operator,
        delay: int = 0,
        alm_value: float | int | None = None,
        color: Color | list[int] = Color.RED,
        alm_value_end: float | int = 0.0,
        func_name: str | None = None
    ):
        self.idx = idx
        self.code = code
        self.text = text
        if alm_value is not None:
            if not isinstance(alm_value, float):
                self.alm_value = float(alm_value)
            self.alm_value = alm_value
        else:
            self.alm_value = self.ascii_to_dec(code)
        self.alm_group = alm_group
        self.alm_class = alm_class
        self.operator = operator.value
        self.delay = delay
        self.color = self.get_color_value(color.value)
        self.alm_value_end = alm_value_end
        if func_name is None:
            self.func_name = "<no function linked>"
        else:
            self.func_name = func_name
    
    def get_color_value(self, rgb_code: Color | list[int]) -> int:
        if not isinstance(rgb_code, list) and len(rgb_code) == 3:
            raise ValueError("Цвет должен быть либо типа Color, либо списком из 3 чисел 0-255 [R, G, B]")

        R, G, B = rgb_code
        return (B << 16) | (G << 8) | R
    
    def ascii_to_dec(self, ascii_str: str) -> int:
        if len(ascii_str) != 2:
            raise ValueError("Входная строка должна состоять ровно из 2 символов")
        
        dec_high = ord(ascii_str[0])
        dec_low = ord(ascii_str[1])

        dec_res = dec_high * 256 + dec_low
        return dec_res

    def to_xml(self) -> ET.Element:
        state_node = ET.Element(f"State_{self.idx}", {
            "NODE": "zenOn(R) embedded object",
            "TYPE": "1"
        })

        ET.SubElement(state_node, "Text").text = self.text
        ET.SubElement(state_node, "Status").text = "529"
        ET.SubElement(state_node, "GruppeIdx").text = str(self.alm_group)
        ET.SubElement(state_node, "KlasseIdx").text = str(self.alm_class)
        ET.SubElement(state_node, "Function").text = self.func_name
        ET.SubElement(state_node, "Color").text = str(self.color)
        ET.SubElement(state_node, "DelayTime").text = str(self.delay)
        ET.SubElement(state_node, "UserProperty1")
        ET.SubElement(state_node, "UserProperty2")
        ET.SubElement(state_node, "HelpFile")
        ET.SubElement(state_node, "HelpTopic")
        ET.SubElement(state_node, "CheckArt").text = str(self.operator)
        ET.SubElement(state_node, "ReaAlarm").text = f"{self.alm_value:.6f}"
        ET.SubElement(state_node, "ReaWert").text = "0"
        ET.SubElement(state_node, "ReaWertMaske").text = "0"
        ET.SubElement(state_node, "ReaWertFlanke").text = "0"
        ET.SubElement(state_node, "ReaStatusStd").text = "0"
        ET.SubElement(state_node, "ReaStatusExt").text = "0"
        ET.SubElement(state_node, "ReaStatusMaskeStd").text = "0"
        ET.SubElement(state_node, "ReaStatusMaskeExt").text = "0"
        ET.SubElement(state_node, "ReaStatusFlankeStd").text = "0"
        ET.SubElement(state_node, "ReaStatusFlankeExt").text = "0"
        ET.SubElement(state_node, "ReaAlarmBis").text = f"{self.alm_value_end:.6f}"
        ET.SubElement(state_node, "AllValues").text = "0"
        ET.SubElement(state_node, "Counter").text = "0"
        ET.SubElement(state_node, "Hysterese").text = "0.000000"
        ET.SubElement(state_node, "Wildcards").text = "FALSE"
        ET.SubElement(state_node, "CaseSensitive").text = "FALSE"
        ET.SubElement(state_node, "ReaStringValue")

        return state_node
    

def states_to_xml(
    states: list[State],
    rematrix_name: str,
    rematrix_type: str,
    filename: str | None = None
):
    if filename is None:
        _filename = rematrix_name
    else:
        _filename = filename
    
    subject_node = ET.Element("Subject", {
        "ShortName": "zenOn(R) exported project",
        "MainVersion": "7200"
    })
    apartment_node = ET.Element("Apartment", {
        "ShortName": "zenOn(R) reaction matrix list",
        "Version": "7200"
    })
    rematrix_node = ET.Element("Rematrix", {
        "ShortName": rematrix_name,
        "TypeID": "2"
    })

    for state in states:
        rematrix_node.append(state.to_xml())

    ET.SubElement(rematrix_node, "Name").text = rematrix_name
    ET.SubElement(rematrix_node, "Type").text = rematrix_type
    ET.SubElement(rematrix_node, "SystemModelGroup")

    apartment_node.append(rematrix_node)
    subject_node.append(apartment_node)

    xml_bytes = ET.tostring(subject_node, encoding='utf-16')
    with open(_filename, 'wb') as f:
        f.write(xml_bytes)


if __name__ == "__main__":
    from settings import common_settings, errors

    REMATRIX_NAME = common_settings.pop('rematrix_name')
    REMATRIX_TYPE = common_settings.pop('rematrix_type')

    states = []
    for idx, error in enumerate(errors):
        _idx = idx + 1
        error.update(common_settings)
        state = State(idx=_idx, **error)
        states.append(state)

    states_to_xml(
        states=states,
        filename='RTP_AC_err_codes.xml',
        rematrix_name=REMATRIX_NAME,
        rematrix_type=REMATRIX_TYPE
    )
    
