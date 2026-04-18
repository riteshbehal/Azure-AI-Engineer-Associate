from dotenv import load_dotenv
import os
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
from io import BytesIO

# Import Azure Face API SDK
from azure.cognitiveservices.vision.face import FaceClient
from azure.cognitiveservices.vision.face.models import FaceAttributeType
from msrest.authentication import CognitiveServicesCredentials

def main():
    global face_client

    try:
        # Load environment variables
        load_dotenv()
        cog_endpoint = os.getenv('AI_SERVICE_ENDPOINT')
        cog_key = os.getenv('AI_SERVICE_KEY')

        if not cog_endpoint or not cog_key:
            raise Exception("AI_SERVICE_ENDPOINT or AI_SERVICE_KEY not set in .env file.")

        # Authenticate Face client
        credentials = CognitiveServicesCredentials(cog_key)
        face_client = FaceClient(cog_endpoint, credentials)

        while True:
            print('1: Detect faces\nAny other key to quit')
            command = input('Enter a number: ')
            if command != '1':
                print("Exiting...")
                break

            image_path = input('Enter the path of the image file (e.g., images/people.jpg): ').strip()
            if not os.path.isfile(image_path):
                print("File not found:", image_path)
                continue

            DetectFaces(image_path)

    except Exception as ex:
        print("Error:", ex)

def DetectFaces(image_path):
    print('Detecting faces in', image_path)

    # Features to retrieve
    features = [
        FaceAttributeType.occlusion,
        FaceAttributeType.blur,
        FaceAttributeType.glasses
    ]

    try:
        # Open image
        with open(image_path, "rb") as image_data:
            image_bytes = image_data.read()

        # Detect faces
        faces = face_client.face.detect_with_stream(
            image=BytesIO(image_bytes),
            return_face_attributes=features,
            detection_model='detection_03',
            return_face_id=False
        )

        if not faces:
            print("No faces detected.")
            return

        # Prepare image
        image = Image.open(BytesIO(image_bytes))
        draw = ImageDraw.Draw(image)
        color = 'lightgreen'
        face_count = 0

        for face in faces:
            face_count += 1
            print('\nFace number {}'.format(face_count))

            detected_attributes = face.face_attributes.as_dict()

            if 'blur' in detected_attributes:
                print('Blur: {}'.format(detected_attributes['blur']['blur_level']))
                for blur_name in detected_attributes['blur']:
                    print('  {}: {}'.format(blur_name, detected_attributes['blur'][blur_name]))

            if 'occlusion' in detected_attributes:
                print('Occlusion: {}'.format(detected_attributes['occlusion']))
                for occlusion_name in detected_attributes['occlusion']:
                    print('  {}: {}'.format(occlusion_name, detected_attributes['occlusion'][occlusion_name]))

            if 'glasses' in detected_attributes:
                print('Glasses: {}'.format(detected_attributes['glasses']))

            # Draw rectangle
            rect = face.face_rectangle
            draw.rectangle(
                [(rect.left, rect.top), (rect.left + rect.width, rect.top + rect.height)],
                outline=color, width=3
            )
            draw.text((rect.left, rect.top - 10), f'Face {face_count}', fill=color)

        # Show and save
        plt.figure(figsize=(10, 8))
        plt.axis('off')
        plt.imshow(image)
        plt.tight_layout()
        plt.show()
        image.save('detected_faces.jpg')
        print('Image saved as detected_faces.jpg')

    except Exception as e:
        print("Face detection failed:", e)

if __name__ == "__main__":
    main()
