import discord
from nudenet import NudeDetector
import requests
import os
import json
import asyncio
from transformers import pipeline
from PIL import Image
from skimage.metrics import structural_similarity as ssim
import cv2



intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
nude_detector = NudeDetector()  # ✅ Renamed from 'detector'

# Channel IDs
FETCHING_CHANNEL_ID = 1456398119167201371
SUGGESTIVE_CHANNEL_ID = 1456466561362559018
SEXY_CHANNEL_ID = 1456466590974476289

# Will store channel objects
fetching_channel = None
suggestive_channel = None
sexy_channel = None
img1 = "discord1.png"


def calculate_ssim(imageA_path, imageB_path):
    imageA = cv2.imread(imageA_path)
    imageB = cv2.imread(imageB_path)

    grayA = cv2.cvtColor(imageA, cv2.COLOR_BGR2GRAY)
    grayB = cv2.cvtColor(imageB, cv2.COLOR_BGR2GRAY)

    score, diff = ssim(grayA, grayB, full=True)
    print(f"SSIM Score: {score}")
    
    return score


class ImprovedGenderDetector:
    def __init__(self):
        self.classifier = pipeline(
            "image-classification",
            model="rizvandwiki/gender-classification-2"
        )
    
    def detect_gender(self, image_path):
        try:
            result = self.classifier(image_path)
            gender = result[0]['label']
            confidence = result[0]['score'] * 100
            
            # Normalize output
            if 'female' in gender.lower() or 'woman' in gender.lower():
                gender = 'Woman'
            else:
                gender = 'Man'
            
            return gender, confidence
        except Exception as e:
            print(f"Error: {e}")
            return None, 0


# ✅ Create gender detector once at startup
gender_detector = ImprovedGenderDetector()


@client.event
async def on_ready():
    global fetching_channel, suggestive_channel, sexy_channel
    
    print(f'✅ {client.user.name} is ready!')
    
    # Get channels once
    fetching_channel = client.get_channel(FETCHING_CHANNEL_ID)
    suggestive_channel = client.get_channel(SUGGESTIVE_CHANNEL_ID)
    sexy_channel = client.get_channel(SEXY_CHANNEL_ID)
    
    print(f'Channels loaded successfully')


@client.event
async def on_message(message):
    # Only process messages from specific user
    if message.author.id != 1464272914231722045:
        return
    
    # Check if message is a trigger command
    if message.content.lower() != '!scan':
        return
    
    await message.channel.send('🔍 Starting scan...')
    
    # Load members data
    with open('server_member4.json') as f:
        data = json.load(f)
    
    processed = 0
    women_found = 0
    
    for member in data['members']:
        avatar_url = member['avatar']
        username = member['username']
        user_id = member['id']
        
        print(f"Processing: {username}")
        
        # Download avatar
        try:
            response = requests.get(avatar_url, timeout=10)  # ✅ Add timeout to download
            response.raise_for_status()  # ✅ Check for HTTP errors
            temp_file = f'/tmp/temp_{user_id}.jpg'
            
            with open(temp_file, 'wb') as f:
                f.write(response.content)
            
            # Wait a bit to ensure image is saved properly
            
            # Detect gender using the global gender_detector
            print(f"  Analyzing gender...")
            gender, conf = gender_detector.detect_gender(temp_file)  # ✅ Use gender_detector
            
            if gender == 'Woman':
                women_found += 1
                
                # Send to fetching channel first
                if fetching_channel:
                    await fetching_channel.send(f"{username}")
                    await fetching_channel.send(avatar_url)
                
                # Wait before NSFW detection
                
                # Detect NSFW using nude_detector
                print(f"  Analyzing NSFW content...")
                results = nude_detector.detect(temp_file)  # ✅ Use nude_detector
                
                # Calculate scores
                explicit_classes = ['FEMALE_GENITALIA_EXPOSED', 'MALE_GENITALIA_EXPOSED', 
                                   'ANUS_EXPOSED', 'FEMALE_BREAST_EXPOSED']
                sexy_classes = ['BUTTOCKS_EXPOSED', 'BELLY_EXPOSED']
                suggestive_classes = ['FEMALE_GENITALIA_COVERED', 'MALE_GENITALIA_COVERED', 
                                     'FEMALE_BREAST_COVERED', 'BUTTOCKS_COVERED']
                
                explicit_score = max([r['score'] for r in results if r['class'] in explicit_classes] or [0])
                sexy_score_val = max([r['score'] for r in results if r['class'] in sexy_classes] or [0])
                suggestive_score = max([r['score'] for r in results if r['class'] in suggestive_classes] or [0])
                
                print(f"  Scores - Explicit: {explicit_score:.2f}, Sexy: {sexy_score_val:.2f}, Suggestive: {suggestive_score:.2f}")

                # Send to appropriate channel based on score
                if explicit_score > 0:
                        await sexy_channel.send(f"{username}")
                        await sexy_channel.send(avatar_url)
                        print(f"  🔥 Sent to sexy channel (explicit)")
                elif sexy_score_val > 0:
                    if sexy_channel:
                        try:
                            similar = calculate_ssim(img1, temp_file)
                            if similar <= 0:
                                await sexy_channel.send(f"{username}")
                                await sexy_channel.send(avatar_url)
                                print(f"  💋 Sent to sexy channel")
                            else:
                                pass
                        except Exception as e:
                            await sexy_channel.send(f"{username}")
                            await sexy_channel.send(avatar_url)
                            print(f"  💋 Sent to sexy channel")
                elif suggestive_score > 0:
                    if suggestive_channel:
                        await suggestive_channel.send(f"{username}")
                        await suggestive_channel.send(avatar_url)
                        print(f"  ⚡ Sent to suggestive channel")
                else:
                    print(f"  ✅ Safe content")
            
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            processed += 1
            
            # Progress update and rate limiting
            if processed % 10 == 0:
                await message.channel.send(f'📊 Processed {processed} members, found {women_found} women...')
            
        except Exception as e:
            print(f"❌ Error processing {username}: {e}")
            continue
    
    await message.channel.send(f'✅ Scan complete! Processed {processed} members, found {women_found} women.')


client.run(os.getenv('DISCORD_TOKEN'))
