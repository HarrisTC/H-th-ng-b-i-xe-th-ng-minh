#           RUN CAMRERA:
#    "C:/Users/TO HOANG/AppData/Local/Programs/Python/Python312/python.exe" backend.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import os
from ultralytics import YOLO
model = YOLO("last.pt")
import numpy as np
from paint import paint

app = Flask(__name__)
CORS(app)

@app.route('/upload', methods=['POST'])
def upload_image():
    try:
        confidence_threshold = 0.75
        data = request.json
        image_data = data['image']
        print("Hello!")
        # Decode the base64 image
        image_bytes = base64.b64decode(image_data)
        image_path = 'backend.jpg'

        # Save the image as backend.jpg
        with open(image_path, 'wb') as image_file:
            image_file.write(image_bytes)
        
        results = model([image_path], conf=confidence_threshold)  # return a list of Results objects

        # Process results list
        array = []
        for result in results:
            boxes = result.boxes  # Boxes object for bounding box outputs
            for i, box in enumerate(boxes):
                print(f"=================={i}===================")
                b = box.xyxy[0]  # get box coordinates in (left, top, right, bottom) format
                center_x = (b[0]+b[2])/2
                center_y = (b[1]+b[3])/2
                c = box.cls  # nhãn đánh trên ô tô 
                #  print(b)
                #  print(c)
                array.append({"cor": {"x": np.round(center_x.tolist(),2), "y": np.round(center_y.tolist(),2)}, "label": int(c.tolist()[0])})
            result.save(image_path)
            result.save("result.jpg")
        print(array)
        sorted_data = sorted(array, key=lambda x: x['cor']['y'])
        row1 = sorted_data[-4:]
        row2 = sorted_data[:4]
        row1 = sorted(row1, key=lambda x: x['cor']['x'])
        row2 = sorted(row2, key=lambda x: x['cor']['x'])
        final_array = []
        print("Nhãn của 4 điểm có y thấp nhất:")
        array1 = []
        for item in row2:
            array1.append(item['label'])
            print(item['cor']['x'])
        array2 = []
        print("\nNhãn của 4 điểm có y cao nhất:")
        for item in row1:
            array2.append(item['label'])
            print(item['label'])
        final_array.append(array1)
        final_array.append(array2)
        paint(final_array)
        print(final_array)
        # Convert the saved image back to base64
        with open("grid_image_with_car.png", 'rb') as image_file:
            encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

        return jsonify({'message': 'Image uploaded and converted successfully', 'image': encoded_image}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
