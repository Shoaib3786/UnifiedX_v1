import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/shoaib-ubuntu/ros2_projects/unifiedx_rosws/install/unifiedx_vehicle_py'
