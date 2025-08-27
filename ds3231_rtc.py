import smbus2
import time

# I2C 总线编号（Raspberry Pi 5 可能需要改为 11，视情况而定）
BUS_NUMBER = 1
# DS3231 的 I2C 地址
RTC_ADDRESS = 0x68

def bcd_to_dec(bcd):
    """将 BCD 格式转换为十进制"""
    return (bcd & 0x0F) + ((bcd >> 4) * 10)

def dec_to_bcd(dec):
    """将十进制转换为 BCD 格式"""
    return ((dec // 10) << 4) | (dec % 10)

def read_rtc_time():
    """从 DS3231 读取时间"""
    try:
        bus = smbus2.SMBus(BUS_NUMBER)
        # 读取寄存器 0x00 到 0x06（秒到年）
        data = bus.read_i2c_block_data(RTC_ADDRESS, 0x00, 7)
        
        seconds = bcd_to_dec(data[0] & 0x7F)  # 去掉 CH 位
        minutes = bcd_to_dec(data[1])
        hours = bcd_to_dec(data[2] & 0x3F)    # 24 小时格式
        day = bcd_to_dec(data[3])
        date = bcd_to_dec(data[4])
        month = bcd_to_dec(data[5])
        year = bcd_to_dec(data[6]) + 2000     # 年份从 2000 开始
        
        return f"{year:04d}-{month:02d}-{date:02d} {hours:02d}:{minutes:02d}:{seconds:02d}"
    except Exception as e:
        return f"Error reading RTC time: {e}"
    finally:
        bus.close()

def read_rtc_temperature():
    """从 DS3231 读取温度"""
    try:
        bus = smbus2.SMBus(BUS_NUMBER)
        # 读取温度寄存器 0x11 和 0x12
        data = bus.read_i2c_block_data(RTC_ADDRESS, 0x11, 2)
        # 温度计算：高字节为整数部分，低字节为小数部分（0.25°C 分辨率）
        temp = data[0] + (data[1] >> 6) * 0.25
        return temp
    except Exception as e:
        return f"Error reading temperature: {e}"
    finally:
        bus.close()

def set_rtc_time(year, month, date, hour, minute, second):
    """设置 DS3231 时间"""
    try:
        bus = smbus2.SMBus(BUS_NUMBER)
        # 将时间转换为 BCD 格式
        data = [
            dec_to_bcd(second),  # 秒
            dec_to_bcd(minute),  # 分
            dec_to_bcd(hour),    # 时（24 小时格式）
            dec_to_bcd(1),       # 星期（1-7，假设为周一）
            dec_to_bcd(date),    # 日
            dec_to_bcd(month),   # 月
            dec_to_bcd(year - 2000)  # 年（从 2000 开始）
        ]
        # 写入时间寄存器 0x00 到 0x06
        bus.write_i2c_block_data(RTC_ADDRESS, 0x00, data)
        return "Time set successfully"
    except Exception as e:
        return f"Error setting time: {e}"
    finally:
        bus.close()

def main():
    print("DS3231 RTC Reader")
    # 示例：设置时间（仅需运行一次，之后可注释掉）
    # print(set_rtc_time(2025, 8, 27, 11, 20, 0))  # 设置为 2025-08-27 11:20:00
    
    while True:
        time_str = read_rtc_time()
        temp = read_rtc_temperature()
        print(f"Current time: {time_str}")
        print(f"Temperature: {temp}°C")
        time.sleep(1)

if __name__ == "__main__":
    main()