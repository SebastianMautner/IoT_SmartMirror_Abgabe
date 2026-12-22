from time import sleep

from Services.Radio.radio import RadioManager

radio = RadioManager()
try:
	radio.play("dlf")
	sleep(10)
	radio.stop()
	sleep(5)
	radio.play("bayern3")
	sleep(10)
	radio.play("radiogong")
	sleep(10)
	radio.stop()
finally:
	radio.stop()
