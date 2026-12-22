from time import sleep
from Services.Calendar.Registration.registration_manager import CalendarRegistrationManager

man = CalendarRegistrationManager()

print(man.start())
print(man.is_running())
sleep(60)
print(man.stop())
