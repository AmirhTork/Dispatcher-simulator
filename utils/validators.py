from PyQt5.QtGui import QIntValidator

def make_int_validator(minimum=0, maximum=99999):
    return QIntValidator(minimum, maximum)
