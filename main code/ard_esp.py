#           RUN THIS CMD:
#    "C:/Users/TO HOANG/AppData/Local/Programs/Python/Python39-32/python.exe" ard_esp.py

#           RUN CAMRERA:
#    "C:/Users/TO HOANG/AppData/Local/Programs/Python/Python312/python.exe" backend.py

import sys, re, serial, openpyxl, time, mysql.connector, subprocess
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QTextBrowser, QPushButton
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5 import uic,QtGui
from datetime import datetime

# Conect DATABASE
db = mysql.connector.connect(user='root', password='08202002', host='localhost', database='card')
mycursor = db.cursor()

# Specify the serial port and baud rate
ser = serial.Serial('COM3', 9600)  # Replace 'COMx' with the appropriate serial port for your Arduino
ser_2 = serial.Serial('COM8', 9600)  # Replace 'COMx' with the appropriate serial port for your Arduino

class SerialReaderThread(QThread):
    data_received = pyqtSignal(str)
    def run(self):
        while True:
            line = ser.readline()
            decoded_line = line.decode('utf-8').rstrip()
            self.data_received.emit(decoded_line)  # Signal with COM3 identifier

class SerialReaderThread_out(QThread):
    data_received = pyqtSignal(str)
    def run(self):
        while True:
            line_2 = ser_2.readline()
            decoded_line_2 = line_2.decode('utf-8').rstrip()
            self.data_received.emit(decoded_line_2)  # Signal with COM8 identifier



class UI(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("arduino.ui", self)

        # Connect Ui
        self.uid_in       = self.findChild(QLabel, "uid_in")
        self.time_in_in   = self.findChild(QLabel, "time_in_in")
        self.time_out_in  = self.findChild(QLabel, "time_out_in")
        self.time_out_out = self.findChild(QLabel, "time_out_out")
        self.uid_out      = self.findChild(QLabel, "uid_out")
        self.output       = self.findChild(QTextBrowser, "log")
        self.gate_open    = self.findChild(QPushButton , "button_open")
        self.gate_close   = self.findChild(QPushButton , "button_close")
        self.change_data  = self.findChild(QPushButton , "button_change")
        self.price        = self.findChild(QLabel , "price")
        self.bag          = self.findChild(QLabel , "label_2")
        self.change_data.setIcon(QtGui.QIcon('change.png'))
        self.change_data.clicked.connect(self.runBatch)
        
        pixmap = QtGui.QPixmap('money-bag.png')
        self.bag.setPixmap(pixmap)
        #self.bag.resize(pixmap.width(), pixmap.height())

        self.show()
        self.output.append("------------     OK     --------------")
        
        # CONTROL GATE
        self.gate_open.clicked.connect(self.open_gate)
        self.gate_close.clicked.connect(self.close_gate)
        
        # SERIAL
        self.serial_reader_thread = SerialReaderThread()
        self.serial_reader_thread.data_received.connect(self.handle_serial_data)    # handle  serial in 
        self.serial_reader_thread.start()
        
        self.serial_reader_thread_out = SerialReaderThread_out()
        self.serial_reader_thread_out.data_received.connect(self.handle_serial_data_out)     # handle serial out
        self.serial_reader_thread_out.start()

        # EXCEL
        # file_path = os.path.join("D:\coding\Python Project", str(datetime.now().strftime("%Y-%m-%d"))+'_output_data.xlsx')
        # if os.path.exists(file_path):  
        try:
            self.workbook = openpyxl.load_workbook("D:\coding\Python Project"+str(datetime.now().strftime("%Y-%m-%d")) + '_output_data.xlsx')
        except FileNotFoundError:
            # Create a new workbook if the file doesn't exist
            self.workbook = openpyxl.Workbook()
            self.sheet = self.workbook.active
            self.sheet.append(["Timestamp", "UID", "Status"])
        # self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active
        self.workbook.save(datetime.now().strftime("%Y-%m-%d") + '_output_data.xlsx')
        self.workbook.close()

    # GET IN
    def handle_serial_data(self, decoded_line):
        if re.findall("(?<=UID\sin\s:\s)[0-9A-Z\s]{11}", decoded_line):
            res = re.findall("(?<=UID\sin\s:\s)[0-9A-Z\s]{11}", decoded_line)
            if self.check_UID(str(res[0])) == True:
                current_time = datetime.now().strftime("%H:%M:%S")
                self.update_TimeStatus_In(str(res[0]))   #update db
                self.uid_in.setText(str(res[0]))
                self.time_in_in.setText(current_time)
                #dic_uid[res[0]] = str(current_time)
                self.output.append(str(datetime.now()) + " - Card " + str(res[0]) + ":  In")
                # Append the data to the Excel sheet
                self.workbook = openpyxl.load_workbook(datetime.now().strftime("%Y-%m-%d") + '_output_data.xlsx')
                self.sheet = self.workbook.active
                self.sheet.append([str(datetime.now()), str(res[0]), "In"])
                self.workbook.save(datetime.now().strftime("%Y-%m-%d") + '_output_data.xlsx')
                self.workbook.close()
                # self.output.append(str(decoded_line))
            else:
                pass
        else:
            pass
    
    # GET OUT
    def handle_serial_data_out(self, decoded_line):        
        if re.findall("(?<=UID\sout\s:\s)[0-9A-Z\s]{11}", decoded_line):
            res = re.findall("(?<=UID\sout\s:\s)[0-9A-Z\s]{11}", decoded_line)
            if self.check_UID_OUT(str(res[0])) == True:
                time_past = self.get_UID_OUT(str(res[0]))     # get time in
                date_format = "%Y-%m-%d %H:%M:%S"
                date_object = datetime.strptime(time_past, date_format)
                formatted_string = date_object.strftime("%d-%m %H:%M")
                self.time_out_in.setText(formatted_string)    #
                # get duration
                time_diff = datetime.now() - date_object
                current_time = str(time_diff).split('.')[0]
                self.time_out_out.setText(current_time)
                time_diff_minutes = (int(time_diff.total_seconds()/60) + 1)*30000
                formatted_price = f"{time_diff_minutes:,.0f}".replace(",", ".")
                self.update_TimeStatus_Out(str(res[0]))   # reset card
                self.uid_out.setText(str(res[0]))
                self.price.setText(str(formatted_price))
                #dic_uid[res[0]] = '-1'
                self.output.append(str(datetime.now()) + " - Card " + str(res[0]) + ":  Out - " + str(formatted_price))
                # Append the data to the Excel sheet
                self.workbook = openpyxl.load_workbook(datetime.now().strftime("%Y-%m-%d") + '_output_data.xlsx')
                self.sheet = self.workbook.active
                self.sheet.append([str(datetime.now()), str(res[0]), "Out"])
                self.workbook.save(datetime.now().strftime("%Y-%m-%d") + '_output_data.xlsx')
                self.workbook.close()
            else:
                pass
        else:
            pass
           
    def closeEvent(self, event):
        self.serial_reader_thread.terminate()
        event.accept()
        
    def open_gate(self):
        x = "O"
        ser.write(x.encode())
        
    def close_gate(self):
        x = "O"
        ser_2.write(x.encode())
        self.price.setText('0')
        
    def check_UID(self, uid):
        mycursor.execute("SELECT Uid FROM card_infor WHERE In_use = 0  and Uid = %s ", (str(uid),))
        myresult = mycursor.fetchone()
        if myresult:
            return True
        else:
            return False
    
    def check_UID_OUT(self, uid):
        mycursor.execute("SELECT Uid FROM card_infor WHERE In_use = 1 and Uid = %s ", (str(uid),))
        myresult = mycursor.fetchone()
        if myresult:
            return True
        else:
            return False
    
    def get_UID_OUT(self, uid):
        mycursor.execute("SELECT Time_in FROM card_infor WHERE In_use = 1 and Uid = %s", (str(uid),))
        result = mycursor.fetchone()
        if result:
            return str(result[0])
        else:
            return ""

        
    def update_TimeStatus_In(self, uid):
        time_in = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format datetime string for MySQL
        mycursor.execute("UPDATE card_infor SET Time_in = %s, In_use = 1 WHERE Uid = %s ", (time_in,str(uid)))
        db.commit()  # Commit the changes
    
    def update_TimeStatus_Out(self, uid):
        mycursor.execute("UPDATE card_infor SET Time_in = '0', In_use = 0 WHERE Uid = %s ", (str(uid),))
        db.commit()  # Commit the changes
        
    
    def runBatch(self):
        try:
            subprocess.Popen('change.bat', shell=True)
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    UIWindow = UI()
    sys.exit(app.exec_())

        