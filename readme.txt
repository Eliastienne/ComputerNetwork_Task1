README.txt
Task1 TCP Socket Programming

姓名：吕书宁
学号：241002418

一、运行环境
操作系统：macOS Sequoia 15.7.4
Python版本：Python 3.13
开发工具：VS Code
抓包工具：Wireshark 4.6.4

二、文件说明
reversetcpclient.py->TCP客户端程序。
reversetcpserver.py->TCP服务器程序。
input.txt->测试输入文件。
output.txt->客户端生成的输出文件。
run_log.txt->程序运行日志。
README.txt->运行说明文档。

三、程序功能
本程序基于TCP Socket实现客户端与服务器之间的通信。
客户端首先读取文本文件，根据指定的Lmin、Lmax和随机种子seed将文件随机划分为多个数据块。客户端计算数据块数量N后，向服务器发送Initialization报文。服务器收到后回复agree报文。随后客户端逐块发送reverseRequest报文，服务器对收到的数据进行字符串反转，并通过reverseAnswer报文返回给客户端。客户端最终将所有反转结果写入output.txt文件，并记录运行日志。
服务器采用多线程方式处理客户端请求，每个客户端连接对应一个独立线程，因此能够同时处理多个客户端连接。

四、报文格式
Initialization报文：
Type（2 Bytes）
N（4 Bytes）
其中Type=1。

agree报文：
Type（2 Bytes）
其中Type=2。

reverseRequest报文：
Type（2 Bytes）
Length（4 Bytes）
Data（Length Bytes）
其中Type=3。

reverseAnswer报文：
Type（2 Bytes）
Length（4 Bytes）
reverseData（Length Bytes）
其中Type=4。

五、程序运行方法
1. 打开终端进入项目目录：
cd ~/Desktop/task1

2. 启动服务器：
python3 reversetcpserver.py
成功后显示：
Server listening on 8888

3. 打开新的终端窗口启动客户端：
python3 reversetcpclient.py 127.0.0.1 8888 input.txt 20 30 42
参数说明：
127.0.0.1 为服务器IP地址。
8888 为服务器端口号。
input.txt 为输入文件。
20 为Lmin。
30 为Lmax。
42 为随机种子seed。

4. 客户端运行结束后生成：
output.txt
run_log.txt

5. 查看日志文件:
执行：
cat run_log.txt

6. Wireshark抓包。
选择：
lo0 (Loopback)
过滤条件：
tcp.port == 8888

7. 验证日志与抓包结果一致，eg：

Initialization报文：
run_log：SEND Initialization N=14
Wireshark：00010000000e
其中：
0001表示Type=1，0000000e表示N=14。

agree报文：
run_log：SEND agree
Wireshark：0002
表示Type=2。

reverseRequest报文：
run_log：SEND reverseRequest block=1
Wireshark：0003 + Length + Data
表示Type=3。

reverseAnswer报文：
run_log：SEND reverseAnswer block=1
Wireshark：0004 + Length + reverseData
表示Type=4。