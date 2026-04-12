
from enum import Enum
import time
from abc import ABC, abstractmethod
import math
import uuid
import copy

# Why str, Enum
# JSON serialization works directly
# No need to manually convert .value
class UserTierType(str, Enum):
    FREE = "FREE"
    PREMIUM = "PREMIUM"

# Why str, Enum
# JSON serialization works directly
# No need to manually convert .value
class RateLimitType(str, Enum):
    FIXEDWINDOW = "FIXEDWINDOW"



# class user details
class User():

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self, user_id:str, user_tier_type:UserTierType):
        self.user_id = user_id
        self.user_tier_type = user_tier_type.value

    # class defined own function
    def getUserId(self):
        return self.user_id
    
    # class defined own function
    def getUserTierType(self):
        return self.user_tier_type
    

class RateLimitConfig():

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self, maxRequests:int, windowInSeconds: int):
        self.maxRequests = maxRequests
        self.windowInSeconds = windowInSeconds

    # class defined own function
    def getMaxRequests(self):
        return self.maxRequests
    
    # class defined own function
    def getWindowInSeconds(self):
        return self.windowInSeconds
        


# abstract class is defined
class RateLimiter(ABC):
    @abstractmethod
    def allowRequest(self, user_class_obj):
        pass


# inheritance class from abstract class for finding the free parking spot
class FixedWindowRateLimiter(RateLimiter):

    def __init__(self, rateLimitType, rateLimitConfig):
        self.rateLimitType = rateLimitType
        self.rateLimitConfig = rateLimitConfig
        self.userIdWiseRequestCntDict = {}
        self.userIdWiseRequestTimeStampWindowDict = {}

    def allowRequest(self, user_class_obj):
        allowed_request_status = False
        userId = user_class_obj.getUserId()
        userMadeTotRequestCnt = self.userIdWiseRequestCntDict.get(userId, 0)
        lastRequestTimeStampWindow = self.userIdWiseRequestTimeStampWindowDict.get(userId, 0)
        curRequestTimeStampWindow = int(time.time())
        diffTotalSeconds = curRequestTimeStampWindow-lastRequestTimeStampWindow
        totalSecondsInWindow = self.rateLimitConfig.getWindowInSeconds()
        maxRequests = self.rateLimitConfig.getMaxRequests()
        if lastRequestTimeStampWindow == 0:
            self.userIdWiseRequestCntDict[userId] = 1
            self.userIdWiseRequestTimeStampWindowDict[userId] = curRequestTimeStampWindow
            allowed_request_status = True
        elif diffTotalSeconds<totalSecondsInWindow:
            if userMadeTotRequestCnt<maxRequests:
                self.userIdWiseRequestCntDict[userId]+= 1
                self.userIdWiseRequestTimeStampWindowDict[userId] = curRequestTimeStampWindow
                allowed_request_status = True
        elif diffTotalSeconds>totalSecondsInWindow:
            self.userIdWiseRequestCntDict[userId] = 1
            self.userIdWiseRequestTimeStampWindowDict[userId] = curRequestTimeStampWindow
            allowed_request_status = True
        return allowed_request_status
    

class RateLimiterFactory():

    def __init__(self):
        pass

    @staticmethod    
    def createRateLimiter(rateLimitType, rateLimitConfig):
        if rateLimitType == "FIXEDWINDOW":
            return FixedWindowRateLimiter(rateLimitType, rateLimitConfig)
        return None


class RateLimiterService():

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self):
        self.rateLimiters = {}
        self.rateLimiters[UserTierType.FREE] = RateLimiterFactory.createRateLimiter(RateLimitType.FIXEDWINDOW, RateLimitConfig(2, 60))
        self.rateLimiters[UserTierType.PREMIUM] = RateLimiterFactory.createRateLimiter(RateLimitType.FIXEDWINDOW, RateLimitConfig(2, 60))

    def allowRequest(self, user_class_obj):
        rate_limiter_class_obj = self.rateLimiters.get(user_class_obj.getUserTierType(), None)
        if rate_limiter_class_obj == None:
            raise Exception (f"No rate limiter configured for user-tier: {user_class_obj.getUserTierType()}")
        return rate_limiter_class_obj.allowRequest(user_class_obj)
    


def Demo():

    rate_limiter_service_class_obj = RateLimiterService()

    # free tier user
    userId = "User123"
    uObj = User(userId, UserTierType.FREE)

    # import threading
    # t1 = threading.Thread(target=rate_limiter_service_class_obj.allowRequest(uObj))
    # t1.start()
    # t1.join()

    for eachUserRequestNo in range(1, 5):
        allowed_request_status = rate_limiter_service_class_obj.allowRequest(uObj)
        print(f"UserRequestNo: {eachUserRequestNo}, UserID: {userId}, AllowedRequestStatus: {allowed_request_status}")


Demo()


    
