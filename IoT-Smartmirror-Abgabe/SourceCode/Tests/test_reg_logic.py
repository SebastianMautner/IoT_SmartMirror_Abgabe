from Services.Calendar.Registration import registration_logic

print(registration_logic.validate("Sebastian3", "webcal://p116-caldav.icloud.com/published/2/MTA1NDkxMzI0NDYxMDU0OQ-Haj6g_cgO_L32BDWC-HwvqNd7-ZqrsNyic2ztZL4OjIcbPT6IYyLmmBaX1n4TLf1gxVrLNXy1OnqsiAVEsm0"))
print(registration_logic.validate("Sebastian", "webcal://p116-caldav.icloud.com/published/2/MTA1NDkxMzI0NDYxMDU0OQ-Haj6g_cgO_L32BDWC-HwvqNd7-ZqrsNyic2ztZL4OjIcbPT6IYyLmmBaX1n4TLf1gxVrLNXy1OnqsiAVEsm0"))
print(registration_logic.validate("Sebastian", ""))
print(registration_logic.validate("a", "https://google.com"))

print(registration_logic.register_calendar("Test", "Test.de"))
print(registration_logic.remove("Test"))
