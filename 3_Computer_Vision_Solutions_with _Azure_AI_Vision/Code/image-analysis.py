from dotenv import load_dotenv
import os
import sys
from azure.core.exceptions import HttpResponseError
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.core.credentials import AzureKeyCredential


def main():
    # Clear the console
    os.system('cls' if os.name == 'nt' else 'clear')

    try:
        # Load configuration settings
        load_dotenv()
        ai_endpoint = os.getenv('AI_SERVICE_ENDPOINT')
        ai_key = os.getenv('AI_SERVICE_KEY')

        if not ai_endpoint or not ai_key:
            raise ValueError("AI_SERVICE_ENDPOINT or AI_SERVICE_KEY is not set in the environment variables.")

        # Get image file path
        image_file = input("Enter the path to the image file: ").strip()
        if len(sys.argv) > 1:
            image_file = sys.argv[1]

        if not os.path.exists(image_file):
            raise FileNotFoundError(f"Image file '{image_file}' not found.")

        with open(image_file, "rb") as f:
            image_data = f.read()

        # Authenticate Azure AI Vision client
        cv_client = ImageAnalysisClient(
            endpoint=ai_endpoint,
            credential=AzureKeyCredential(ai_key)
        )

        # Analyze image
        analyze_image(image_data, cv_client)

    except Exception as ex:
        print(f"Error: {ex}")


def analyze_image(image_data, cv_client):
    print('\nAnalyzing image...')

    try:
        # Get result with specified features to be retrieved
        result = cv_client.analyze(
            image_data=image_data,
            visual_features=[
                VisualFeatures.CAPTION,
                VisualFeatures.DENSE_CAPTIONS,
                VisualFeatures.OBJECTS,
                VisualFeatures.TAGS
            ]
        )

        # Debug: Print result structure
        print("\nResult structure:")
        print(f"Result type: {type(result)}")
        print(f"Available attributes: {dir(result)}")

        # Display analysis results based on the actual attribute names
        # Caption handling
        if hasattr(result, 'caption'):
            print("\nCaption:")
            print(f"Caption: '{result.caption.text}' (confidence: {result.caption.confidence:.2f})")
        
        # Dense captions handling
        if hasattr(result, 'dense_captions'):
            print("\nDense Captions:")
            dense_captions = result.dense_captions
            print(f"Dense captions type: {type(dense_captions)}")
            
            # Check if it has a 'values' attribute as a method
            if hasattr(dense_captions, 'values') and callable(dense_captions.values):
                # Call the values method to get the dictionary
                values_dict = dense_captions.values()
                
                # Check if the result has a 'values' key
                if isinstance(values_dict, dict) and 'values' in values_dict:
                    captions_list = values_dict['values']
                    
                    # Process each caption
                    for caption in captions_list:
                        if isinstance(caption, dict) and 'text' in caption and 'confidence' in caption:
                            print(f"Caption: '{caption['text']}' (confidence: {caption['confidence']:.2f})")
                        else:
                            print(f"Caption: {caption}")
                else:
                    print(f"Unexpected values dictionary structure: {values_dict}")
            else:
                print("Dense captions do not have a callable 'values' attribute.")
        
        # Objects handling
        if hasattr(result, 'objects'):
            print("\nObjects:")
            objects = result.objects
            print(f"Objects type: {type(objects)}")
            
            # Try to access values as a dictionary
            try:
                # First try to access as a dictionary
                if hasattr(objects, '__getitem__') and 'values' in objects:
                    obj_values = objects['values']
                    if isinstance(obj_values, list):
                        for obj in obj_values:
                            if isinstance(obj, dict) and 'name' in obj and 'confidence' in obj:
                                print(f"Object: '{obj['name']}' (confidence: {obj['confidence']:.2f})")
                            else:
                                print(f"Object: {obj}")
                # Try to access as an attribute
                elif hasattr(objects, 'values'):
                    # If values is a method, call it
                    if callable(objects.values):
                        obj_values_dict = objects.values()
                        if isinstance(obj_values_dict, dict) and 'values' in obj_values_dict:
                            obj_list = obj_values_dict['values']
                            for obj in obj_list:
                                if isinstance(obj, dict) and 'name' in obj and 'confidence' in obj:
                                    print(f"Object: '{obj['name']}' (confidence: {obj['confidence']:.2f})")
                                else:
                                    print(f"Object: {obj}")
                    else:
                        print(f"Objects values: {objects.values}")
                else:
                    print(f"Objects data structure not recognized: {objects}")
            except Exception as ex:
                print(f"Error processing objects: {ex}")
        
        # Tags handling
        if hasattr(result, 'tags'):
            print("\nTags:")
            tags = result.tags
            print(f"Tags type: {type(tags)}")
            
            # Try to access values as a dictionary
            try:
                # First try to access as a dictionary
                if hasattr(tags, '__getitem__') and 'values' in tags:
                    tag_values = tags['values']
                    if isinstance(tag_values, list):
                        for tag in tag_values:
                            if isinstance(tag, dict) and 'name' in tag and 'confidence' in tag:
                                print(f"Tag: '{tag['name']}' (confidence: {tag['confidence']:.2f})")
                            else:
                                print(f"Tag: {tag}")
                # Try to access as an attribute
                elif hasattr(tags, 'values'):
                    # If values is a method, call it
                    if callable(tags.values):
                        tag_values_dict = tags.values()
                        if isinstance(tag_values_dict, dict) and 'values' in tag_values_dict:
                            tag_list = tag_values_dict['values']
                            for tag in tag_list:
                                if isinstance(tag, dict) and 'name' in tag and 'confidence' in tag:
                                    print(f"Tag: '{tag['name']}' (confidence: {tag['confidence']:.2f})")
                                else:
                                    print(f"Tag: {tag}")
                    else:
                        print(f"Tags values: {tags.values}")
                else:
                    print(f"Tags data structure not recognized: {tags}")
            except Exception as ex:
                print(f"Error processing tags: {ex}")
        

    except HttpResponseError as e:
        print(f"HTTP Error: {e.status_code} - {e.reason}")
        if hasattr(e, 'error') and hasattr(e.error, 'message'):
            print(f"Message: {e.error.message}")
        else:
            print(f"Error details: {str(e)}")


if __name__ == "__main__":
    main()