from dotenv import load_dotenv
import os
from PIL import Image, ImageDraw
from matplotlib import pyplot as plt

# Azure Vision SDK
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.core.credentials import AzureKeyCredential

def main():
    try:
        # Load environment variables
        load_dotenv()
        ai_endpoint = os.getenv('AI_SERVICE_ENDPOINT')
        ai_key = os.getenv('AI_SERVICE_KEY')

        if not ai_endpoint or not ai_key:
            raise Exception("Missing AI_SERVICE_ENDPOINT or AI_SERVICE_KEY in .env")

        # Authenticate client
        client = ImageAnalysisClient(
            endpoint=ai_endpoint,
            credential=AzureKeyCredential(ai_key)
        )

        print('\n1: Use Read API for image (Lincoln.jpg)\n2: Read handwriting (Note.jpg)\nAny other key to quit\n')
        command = input('Enter a number: ')
        if command == '1':
            image_path = os.path.join('images', 'Lincoln.jpg')
        elif command == '2':
            image_path = os.path.join('images', 'Note.jpg')
        else:
            print("Exiting...")
            return

        analyze_text(client, image_path)

    except Exception as ex:
        print("Error:", ex)

def analyze_text(client, image_path):
    print(f'\nAnalyzing image: {image_path}')

    # Read image as bytes
    with open(image_path, "rb") as f:
        image_data = f.read()

    # Analyze image for text
    result = client.analyze(
        image_data=image_data,
        visual_features=[VisualFeatures.READ]
    )

    if result.read is None or not result.read.blocks:
        print("No text detected.")
        return

    # Open image
    image = Image.open(image_path)
    draw = ImageDraw.Draw(image)
    line_color = "cyan"
    word_color = "magenta"

    print("\nDetected Lines and words:\n")

    for block in result.read.blocks:
        for line in block.lines:
            # ----- LINE -----
            line_points = [(pt.x, pt.y) for pt in line.bounding_polygon]
            # draw.line(line_points + [line_points[0]], fill=line_color, width=3)

            # print(f"\nLine: \"{line.text}\"")
            # print(" Line Bounding Polygon:", line_points)

            # ----- WORDS -----
            for word in line.words:
                word_points = [(pt.x, pt.y) for pt in word.bounding_polygon]
                draw.line(word_points + [word_points[0]], fill=word_color, width=2)
                print(f"  Word: \"{word.text}\"")
                print("   Word Bounding Polygon:", word_points)

    # Show and save image
    plt.figure(figsize=(image.width / 100, image.height / 100))
    plt.axis('off')
    plt.imshow(image)
    plt.tight_layout(pad=0)
    plt.savefig('output.png', bbox_inches='tight', pad_inches=0)
    plt.show()
    print("Image saved as output.png")

if __name__ == "__main__":
    main()
