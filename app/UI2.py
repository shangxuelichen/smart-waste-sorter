from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_Form(object):
    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(966, 541)
        self.textBrowser = QtWidgets.QTextBrowser(Form)
        self.textBrowser.setGeometry(QtCore.QRect(10, 10, 401, 441))
        self.textBrowser.setObjectName("textBrowser")
        self.tingzhi = QtWidgets.QPushButton(Form)
        self.tingzhi.setGeometry(QtCore.QRect(250, 470, 161, 61))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.tingzhi.setFont(font)
        self.tingzhi.setObjectName("tingzhi")
        self.kaishi = QtWidgets.QPushButton(Form)
        self.kaishi.setGeometry(QtCore.QRect(10, 470, 161, 61))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.kaishi.setFont(font)
        self.kaishi.setIconSize(QtCore.QSize(20, 20))
        self.kaishi.setObjectName("kaishi")
        self.video1 = QtWidgets.QLabel(Form)
        self.video1.setGeometry(QtCore.QRect(420, 10, 531, 251))
        self.video1.setObjectName("video1")
        self.video_2 = QtWidgets.QLabel(Form)
        self.video_2.setGeometry(QtCore.QRect(420, 280, 531, 241))
        self.video_2.setObjectName("video_2")

        self.retranslateUi(Form)
        QtCore.QMetaObject.connectSlotsByName(Form)

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "智能垃圾分拣"))
        self.tingzhi.setText(_translate("Form", "停止"))
        self.kaishi.setText(_translate("Form", "开始"))
        self.video1.setText(_translate("Form", "等待开始"))
        self.video_2.setText(_translate("Form", "演示视频"))
