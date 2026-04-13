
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
    TOKENBUCKET = "TOKENBUCKET"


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
    # abstract method is defined
    @abstractmethod
    def allowRequest(self, user_class_obj):
        pass


# inheritance class from abstract class
class FixedWindowRateLimiter(RateLimiter):

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self, rateLimitConfig):
        self.rateLimitConfig = rateLimitConfig
        self.userIdWiseRequestCntDict = {}
        self.userIdWiseRequestTimeStampWindowDict = {}

    # method implementation of abstract class
    def allowRequest(self, user_class_obj):
        allowed_request_status = False
        userId = user_class_obj.getUserId()
        userMadeTotRequestCnt = self.userIdWiseRequestCntDict.get(userId, 0)
        userMadeLastRequestTimeStampWindow = self.userIdWiseRequestTimeStampWindowDict.get(userId, 0)
        userCurRequestTimeStampWindow = int(time.time())
        diffTotalSeconds = userCurRequestTimeStampWindow-userMadeLastRequestTimeStampWindow
        totalSecondsInWindow = self.rateLimitConfig.getWindowInSeconds()
        maxRequests = self.rateLimitConfig.getMaxRequests()
        if userMadeLastRequestTimeStampWindow == 0:
            self.userIdWiseRequestCntDict[userId] = 1
            self.userIdWiseRequestTimeStampWindowDict[userId] = userCurRequestTimeStampWindow
            allowed_request_status = True
        elif diffTotalSeconds<totalSecondsInWindow:
            if userMadeTotRequestCnt<maxRequests:
                self.userIdWiseRequestCntDict[userId]+= 1
                self.userIdWiseRequestTimeStampWindowDict[userId] = userCurRequestTimeStampWindow
                allowed_request_status = True
        elif diffTotalSeconds>totalSecondsInWindow:
            self.userIdWiseRequestCntDict[userId] = 1
            self.userIdWiseRequestTimeStampWindowDict[userId] = userCurRequestTimeStampWindow
            allowed_request_status = True
        return allowed_request_status
    

# inheritance class from abstract class
class TokenBucketRateLimiter(RateLimiter):

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self, rateLimitConfig):
        self.rateLimitConfig = rateLimitConfig
        self.userIdWiseAvailableTokenBucketCntDict = {}
        self.userIdWiseLastRefillTimeTokenBucketDict = {}

       
    # method implementation of abstract class
    def allowRequest(self, user_class_obj):

        allowed_request_status = False
        totalSecondsInWindow = self.rateLimitConfig.getWindowInSeconds()
        maxRequests = self.rateLimitConfig.getMaxRequests()
        userId = user_class_obj.getUserId()
        userCurRequestTimeStampWindow = int(time.time())
        userIdAvailableTokenBucketCnt = self.userIdWiseAvailableTokenBucketCntDict.get(userId, maxRequests)

        # refilling the token bucket logic
        if True:
            allowToAddRefillTokenBucketInSeconds = max(1, totalSecondsInWindow//maxRequests)
            lastRefillTokenBucketTimeStampWindow = self.userIdWiseLastRefillTimeTokenBucketDict.get(userId, userCurRequestTimeStampWindow)
            elapsedSeconds = (userCurRequestTimeStampWindow - lastRefillTokenBucketTimeStampWindow)
            noOfTokenToRefillInBucket = (elapsedSeconds//allowToAddRefillTokenBucketInSeconds)
            if noOfTokenToRefillInBucket>0:
               userIdAvailableTokenBucketCnt = min(maxRequests, userIdAvailableTokenBucketCnt + noOfTokenToRefillInBucket)
               self.userIdWiseLastRefillTimeTokenBucketDict[userId] = lastRefillTokenBucketTimeStampWindow + (noOfTokenToRefillInBucket * allowToAddRefillTokenBucketInSeconds)
            else:
                self.userIdWiseLastRefillTimeTokenBucketDict.setdefault(userId, lastRefillTokenBucketTimeStampWindow)

        self.userIdWiseAvailableTokenBucketCntDict[userId] = userIdAvailableTokenBucketCnt

        if userIdAvailableTokenBucketCnt>0:
            self.userIdWiseAvailableTokenBucketCntDict[userId]-= 1
            allowed_request_status = True

        return allowed_request_status
        
    

# Rate Limiter factory is defined for creating the class object
class RateLimiterFactory():

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self):
        pass

    # static method is defined    
    @staticmethod    
    def createRateLimiter(rateLimitType, rateLimitConfig):
        if rateLimitType == "FIXEDWINDOW":
            return FixedWindowRateLimiter(rateLimitConfig)
        if rateLimitType == "TOKENBUCKET":
            return TokenBucketRateLimiter(rateLimitConfig)
        return None


# class Rate Limiter service is defined
class RateLimiterService():

    # constructor for initializing the parameters
    # It is inbuilt function
    def __init__(self):
        # doing setup of different type of ratelimiters
        self.rateLimiters = {}
        self.rateLimiters[UserTierType.FREE] = RateLimiterFactory.createRateLimiter(RateLimitType.TOKENBUCKET, RateLimitConfig(maxRequests=10, windowInSeconds=60))
        self.rateLimiters[UserTierType.PREMIUM] = RateLimiterFactory.createRateLimiter(RateLimitType.FIXEDWINDOW, RateLimitConfig(maxRequests=100, windowInSeconds=60))

    # class defined own function
    def allowRequest(self, user_class_obj):
        rate_limiter_class_obj = self.rateLimiters.get(user_class_obj.getUserTierType(), None)
        if rate_limiter_class_obj == None:
            raise Exception (f"No rate limiter configured for user-tier: {user_class_obj.getUserTierType()}")
        return rate_limiter_class_obj.allowRequest(user_class_obj)
    


def Demo():

    rate_limiter_service_class_obj = RateLimiterService()

    # free tier user
    print(f"\n==================Free User Tier Request Simulation=============================\n")
    freeUserId = "User123"
    freeUserObj = User(freeUserId, UserTierType.FREE)
    for eachUserRequestNo in range(1, 16):
        allowed_request_status = rate_limiter_service_class_obj.allowRequest(freeUserObj)
        print(f"UserRequestNo: {eachUserRequestNo}, UserID: {freeUserId}, UserTierType: {UserTierType.FREE}, AllowedRequestStatus: {allowed_request_status}")
        time.sleep(0.1)

    # premium tier user
    print(f"\n==================Premium User Tier Request Simulation=============================\n")
    premiumUserId = "User123"
    premiumUserObj = User(premiumUserId, UserTierType.PREMIUM)
    for eachUserRequestNo in range(1, 121):
        allowed_request_status = rate_limiter_service_class_obj.allowRequest(premiumUserObj)
        print(f"UserRequestNo: {eachUserRequestNo}, UserID: {premiumUserId}, UserTierType: {UserTierType.PREMIUM}, AllowedRequestStatus: {allowed_request_status}")
        time.sleep(0.1)    


Demo()


    
