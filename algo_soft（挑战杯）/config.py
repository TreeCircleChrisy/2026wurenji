# config.py 改为单例模式
class AppConfig:
    DOMAIN_SIZE_KM = 40
    IMAGE_X = 1000
    IMAGE_Y = 1000
    def __init__(self):
        self.JING_TARGET = []
        self.JING_TARGET_rec=[]
        self.DONG_TARGET = []

config = AppConfig()

