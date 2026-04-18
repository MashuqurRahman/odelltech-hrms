import requests
from datetime import datetime, timedelta
from datetime import time
from zk import ZK, const
import os

def get_dates(attendances):
    dates = []
    for item in attendances:
        splitted_attendance = str(item).split()
        dates.append(datetime.strptime(splitted_attendance[3], '%Y-%m-%d'))
    max_date = max(dates)
    temp_dates = []
    for i in range(1,30):
        temp_dates.append((max_date - timedelta(days = i)).date())
    temp_dates.sort()
    
    punch_date_list = []
    for item in temp_dates:
        punch_date_list.append(str(item))
    punch_date_list.append(str(max_date.date()))
    
    return punch_date_list    

def get_attendance_logs(attendances, punch_date_list):
    attendance_list = []
    biometric_id_list = []
    for i in attendances:    
        splitted_attendance = str(i).split()   
        biometric_id_list.append(splitted_attendance [1])
        attendance_list.append(splitted_attendance)
    biometric_id_list = list(set(biometric_id_list))

    attendance_logs = []


    for id in biometric_id_list:
        for date in punch_date_list:
            log_list = []
            log_list.append(id)
            log_list.append(date)
            punch_time = []        
            for attendance in attendance_list:
                
                if attendance[1] == id and attendance[3] == date:
                    time = datetime.strptime(attendance[3]+" "+attendance[4],'%Y-%m-%d %H:%M:%S')
                    
                    punch_time.append(str(time))
              
            if punch_time:
                log_list.append(str(punch_time))
                
            if len(log_list) >= 3:
                attendance_logs.append(log_list)
            else:
                continue
    return attendance_logs
def get_access_token():
    url = 'http://127.0.0.1:8000/attendance-log/api/token/'
    headers = {"Content-Type": "application/json; charset=utf-8"
                   
              }

    data = {
        "username": 'attendance_machine',
        "password": '0987@0987',
    }
    response = requests.post(url, headers=headers, json=data)

    return response.json()['access']

def create_post_request(device_id,file):
    token = get_access_token()
    print(token)
    url = 'http://127.0.0.1:8000/attendance-log/api/check-in/'
    headers = {
               "Authorization": "Bearer "+token
               
              }

    data = {
        
        "device_id": device_id,
             
    } 
    response = requests.post(url, headers=headers,data=data,files = {"text_file": file })



    print("Status Code", response.status_code)
    print("JSON Response ", response.json())

# zk = ZK('59.152.60.22', port=4370, timeout=5, password=0, force_udp=False, ommit_ping=False)

# try:
#     #connect to device
#     conn = zk.connect()
#     conn.disable_device()  
#     attendances = conn.get_attendance()
#     punch_date_list = get_dates(attendances)
#     attendance_logs = get_attendance_logs(attendances, punch_date_list)
    
       
# except Exception as e:
#     print ("Process terminate : {}".format(e))
# finally:
#     if conn:
#         conn.disconnect()

# if os.path.exists("machine_attendance3.txt"):
#       os.remove("machine_attendance3.txt")


# with open('machine_attendance3.txt', 'w') as f:
        
#         for item in attendance_logs:
            
#                 f.write("%s\n" % item)
               
                
create_post_request('machine1', open("machine_attendance1.txt", "r"))
create_post_request('machine2', open("machine_attendance2.txt", "r"))
create_post_request('machine3', open("machine_attendance3.txt", "r"))
create_post_request('machine4', open("machine_attendance4.txt", "r"))
create_post_request('machine5', open("machine_attendance5.txt", "r"))

# zk = ZK('59.152.60.22', port=4371, timeout=5, password=0, force_udp=False, ommit_ping=False)

# try:
#     #connect to device
#     conn = zk.connect()
#     conn.disable_device()  
#     attendances = conn.get_attendance()
#     punch_date_list = get_dates(attendances)
#     attendance_logs = get_attendance_logs(attendances, punch_date_list)
    
       
# except Exception as e:
#     print ("Process terminate : {}".format(e))
# finally:
#     if conn:
#         conn.disconnect()

# if os.path.exists("machine_attendance2.txt"):
#       os.remove("machine_attendance2.txt")


# with open('machine_attendance2.txt', 'w') as f:
        
#         for item in attendance_logs:
            
#                 f.write("%s\n" % item)
               
                
# create_post_request('machine2', open("machine_attendance2.txt", "r"))

# zk = ZK('59.152.60.22', port=4372, timeout=5, password=0, force_udp=False, ommit_ping=False)

# try:
#     #connect to device
#     conn = zk.connect()
#     conn.disable_device()  
#     attendances = conn.get_attendance()
#     punch_date_list = get_dates(attendances)
#     attendance_logs = get_attendance_logs(attendances, punch_date_list)
    
       
# except Exception as e:
#     print ("Process terminate : {}".format(e))
# finally:
#     if conn:
#         conn.disconnect()

# if os.path.exists("machine_attendance3.txt"):
#       os.remove("machine_attendance3.txt")


# with open('machine_attendance3.txt', 'w') as f:
        
#         for item in attendance_logs:
            
#                 f.write("%s\n" % item)
               
                
# create_post_request('machine3', open("machine_attendance3.txt", "r"))
# zk = ZK('59.152.60.22', port=4373, timeout=5, password=0, force_udp=False, ommit_ping=False)

# try:
#     #connect to device
#     conn = zk.connect()
#     conn.disable_device()  
#     attendances = conn.get_attendance()
#     punch_date_list = get_dates(attendances)
#     attendance_logs = get_attendance_logs(attendances, punch_date_list)
    
       
# except Exception as e:
#     print ("Process terminate : {}".format(e))
# finally:
#     if conn:
#         conn.disconnect()

# if os.path.exists("machine_attendance4.txt"):
#       os.remove("machine_attendance4.txt")


# with open('machine_attendance4.txt', 'w') as f:
        
#         for item in attendance_logs:
            
#                 f.write("%s\n" % item)
               
                
# create_post_request('machine4', open("machine_attendance4.txt", "r"))

# zk = ZK('59.152.60.22', port=4374, timeout=5, password=0, force_udp=False, ommit_ping=False)

# try:
#     #connect to device
#     conn = zk.connect()
#     conn.disable_device()  
#     attendances = conn.get_attendance()
#     punch_date_list = get_dates(attendances)
#     attendance_logs = get_attendance_logs(attendances, punch_date_list)
    
       
# except Exception as e:
#     print ("Process terminate : {}".format(e))
# finally:
#     if conn:
#         conn.disconnect()

# if os.path.exists("machine_attendance5.txt"):
#       os.remove("machine_attendance5.txt")


# with open('machine_attendance5.txt', 'w') as f:
        
#         for item in attendance_logs:
            
#                 f.write("%s\n" % item)
               
                
# create_post_request('machine5', open("machine_attendance5.txt", "r"))