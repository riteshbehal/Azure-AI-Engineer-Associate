from dotenv import load_dotenv
import os

# Import namespaces
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient

def main():
    try:
        # Get Configuration Settings
        load_dotenv()
        ai_endpoint = os.getenv('AI_SERVICE_ENDPOINT')
        ai_key = os.getenv('AI_SERVICE_KEY')

        # Create client using endpoint and key
        text_analytics_client = TextAnalyticsClient(
            endpoint=ai_endpoint,
            credential=AzureKeyCredential(ai_key)
        )


        # Analyze each text file in the reviews folder
        reviews_folder = 'reviews'
        for file_name in os.listdir(reviews_folder):
            # Read the file contents
            print('\n-------------\n' + file_name)
            text = open(os.path.join(reviews_folder, file_name), encoding='utf8').read()
            print('\n' + text)

            # Get language
            response = text_analytics_client.detect_language(documents=[text])[0]
            print('\nLanguage: ' + response.primary_language.name + ' (' + response.primary_language.iso6391_name + ')')

            # Get sentiment
            response = text_analytics_client.analyze_sentiment(documents=[text])[0]

            if not response.is_error:
                print('\nSentiment: ' + response.sentiment)
                print('Confidence Scores:')
                for key, value in vars(response.confidence_scores).items():
                    print(f' - {key}: {value}')
            else:
                print(f'\nSentiment Analysis Error: {response.error.message}')

            # Get key phrases
            response = text_analytics_client.extract_key_phrases(documents=[text])[0]
            print('\nKey Phrases:')
            for phrase in response.key_phrases:
                print(' - ' + phrase)

            # Get entities
            response = text_analytics_client.recognize_entities(documents=[text])[0]
            print('\nEntities:')
            for entity in response.entities:
                print(' - ' + entity.text + ' (' + entity.category + '): ' + str(entity.confidence_score))

            # Get linked entities
            response = text_analytics_client.recognize_linked_entities(documents=[text])[0]
            print('\nLinked Entities:')
            for entity in response.entities:
                print(f" - {entity.name} ({entity.data_source})")
                print(f"   URL: {entity.url}")
                if entity.matches:
                    print(f"   Confidence Score: {entity.matches[0].confidence_score}")

    except FileNotFoundError as ex:
        print("File not found. Please ensure the reviews folder exists and contains text files.")
    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()