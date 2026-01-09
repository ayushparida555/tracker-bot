# app.py
from flask import Flask, request, jsonify
import phonenumbers
from phonenumbers import geocoder, carrier
import urllib.parse

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

@app.route('/webhook', methods=['POST'])
def webhook():
    req = request.get_json(force=True)
    
    query_result = req.get('queryResult')
    intent_name = query_result.get('intent').get('displayName')
    
    # 3. Extract parameters
    parameters = query_result.get('parameters')

    # 4. Check if the intent is 'track.number'
    if intent_name == 'track.number':
        # Get the number from the parameters. 
        # CAUTION: Ensure this key matches your Dialogflow parameter name exactly!
        target_number = parameters.get('phone-number')
        return track_logic(target_number)

    return jsonify({"fulfillmentText": "I'm not sure how to help with that."})

def track_logic(number_str):
    try:
        # A. Parse the number
        # We assume 'US' as default if user forgets country code, but + is preferred.
        parsed_number = phonenumbers.parse(number_str, "US")

        # B. Check validity
        if not phonenumbers.is_valid_number(parsed_number):
            return jsonify({"fulfillmentText": f"The number {number_str} doesn't look valid."})

        # C. Extract Data
        # Get location (e.g., "California, USA")
        location = geocoder.description_for_number(parsed_number, "en")
        # Get carrier (e.g., "Verizon")
        service_provider = carrier.name_for_number(parsed_number, "en")

        # Handle empty results
        if not location: location = "Unknown Region"
        if not service_provider: service_provider = "Unknown Carrier"

        # D. Create Map Link
        # URL encode the location (e.g., "New York" becomes "New%20York")
        encoded_query = urllib.parse.quote(location)
        map_link = f"https://www.google.com/maps/search/?api=1&query={encoded_query}"

        # E. Format the message for Telegram
        response_text = (
            f"📱 **Analysis Report**\n"
            f"-------------------\n"
            f"🔢 **Number:** {number_str}\n"
            f"📍 **Location:** {location}\n"
            f"📡 **Carrier:** {service_provider}\n\n"
            f"🗺️ [View on Google Maps]({map_link})"
        )

        # F. Return to Dialogflow
        return jsonify({
            "fulfillmentText": response_text,
            "parse_mode": "Markdown" # Tells Telegram to format bold text and links
        })

    except Exception as e:
        return jsonify({"fulfillmentText": f"Error occurred: {str(e)}"})

if __name__ == '__main__':
    app.run(port=5000)