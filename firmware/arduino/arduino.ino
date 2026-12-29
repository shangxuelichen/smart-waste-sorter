#include <Servo.h> // 声明调用Servo.h库
#include <Arduino.h>
#define SERVO_PIN1 10 // 宏定义舵机控制引脚
#define SERVO_PIN2 9
Servo myservo1;
Servo myservo2;  // 创建一个舵机类，命名为myservo

void setup()
{
  myservo1.attach(SERVO_PIN1);
  myservo2.attach(SERVO_PIN2);
  Serial.begin(115200);
  while(!Serial){
    ;
  }
  clearSerialBuffer();
}

void clearSerialBuffer() {
    while (Serial.available()) {
        Serial.read(); // 读取并丢弃所有可用的数据
    }
}

void loop()
{

   myservo1.write(0);  // 初始位置
   if (Serial.available() > 0) {
        String data = Serial.readStringUntil('\n'); // 读取一行数据
        int commaIndex = data.indexOf(',');
        if (commaIndex >= 0) {
            float confidence = data.substring(0, commaIndex).toFloat(); // 使用toFloat()
            float label = data.substring(commaIndex + 1).toFloat();
            if(confidence > 0.6){
            // 处理接收到的标签和置信度
            switch((int)label)
            {
              case 0:
                  myservo2.write(180);
                  delay(1000);  // 舵机动作
                  myservo2.write(90);
                  delay(1000);
                  // 发送信号给Python，表示舵机动作完成
                  Serial.println("Servo Done");
                  Serial.println("recyclable"); // 向Python发出类别，使qt界面统计个数
                  delay(100);  // 添加延迟，避免过于频繁地发送信号
                  break;
              case 1:
                  myservo1.write(60);
                  delay(1000);
                  myservo2.write(180);
                  delay(1000);
                  myservo2.write(90);
                  delay(1000);
                  myservo1.write(0);
                  delay(1000);
                  Serial.println("Servo Done");
                  Serial.println("hazardous");
                  delay(100);
                  break;
              case 2:
                  myservo2.write(0);
                  delay(1000);
                  myservo2.write(90);
                  delay(1000);
                  Serial.println("Servo Done");
                  Serial.println("kitchen");
                  delay(100);
                  break;
              case 3:
                  myservo1.write(60);
                  delay(1000);
                  myservo2.write(0);
                  delay(1000);
                  myservo2.write(90);
                  delay(1000);
                  myservo1.write(0);
                  delay(1000);
                  Serial.println("Servo Done");
                  Serial.println("other");
                  delay(100);
                  break;
            }

            }
        }
    }
}
