import discord
from nudenet import NudeDetector
import requests
import os

client = discord.Client()
detector = NudeDetector()

@client.event
async def on_ready():
    print(f'✅ Bot is online as {client.user}')


def gender(image):
    # Load image
    image_path = 'women.jpg'
    image = cv2.imread(image_path)

    if image is None:
        print(f"Error: Could not read image from {image_path}")
    else:
        # Analyze the image for age and gender
        # DeepFace handles face detection internally
        analysis = DeepFace.analyze(image_path, actions=['gender'])

        # Print results (the output is a list of dictionaries, one for each face)
        for result in analysis:
            gender = result['gender']
        
        if gender['Woman'] > 50.0:
            gender = 'Women'
        else: 
            gender = 'Men'

        return gender


@client.event
async def on_message(message):
    if message.author.id == 1454846665608663110:
        if message.attachments:
            attachment_url = str(message.attachments[0].url)
            response = requests.get(attachment_url)
            
            temp_file = f'/tmp/temp_{message.author.id}.jpg'
            with open(temp_file, 'wb') as f:
                f.write(response.content)
            
            try:
                # Detect NSFW content
                results = detector.detect(temp_file)
                
                # Calculate scores by category (CORRECT class names)
                explicit_classes = ['FEMALE_GENITALIA_EXPOSED', 'MALE_GENITALIA_EXPOSED', 
                                   'ANUS_EXPOSED', 'FEMALE_BREAST_EXPOSED']
                
                sexy_classes = ['BUTTOCKS_EXPOSED', 'BELLY_EXPOSED']
                
                suggestive_classes = ['FEMALE_GENITALIA_COVERED', 'MALE_GENITALIA_COVERED', 
                                     'FEMALE_BREAST_COVERED', 'BUTTOCKS_COVERED']
                
                explicit_score = max([r['score'] for r in results if r['class'] in explicit_classes] or [0])
                sexy_score = max([r['score'] for r in results if r['class'] in sexy_classes] or [0])
                suggestive_score = max([r['score'] for r in results if r['class'] in suggestive_classes] or [0])
                
                # Send detailed analysis
                await message.channel.send(
                    f"**Image Classification:**\n"
                    f"🔞 **Explicit**: {explicit_score*100:.1f}%\n"
                    f"💋 **Sexy**: {sexy_score*100:.1f}%\n"
                    f"⚠️ **Suggestive**: {suggestive_score*100:.1f}%"
                )
                
                # Show top detections
                if results:
                    top_detections = sorted(results, key=lambda x: x['score'], reverse=True)[:5]
                    detections = "\n".join([f"- {r['class']}: {r['score']*100:.1f}%" for r in top_detections])
                    await message.channel.send(f"**Top Detections:**\n{detections}")
                
                # Final verdict
                if explicit_score > 0.6:
                    await message.channel.send(f'🚫 **EXPLICIT NSFW** detected!')
                elif sexy_score > 0.7:
                    await message.channel.send(f'⚠️ **NSFW (Sexy)** detected!')
                elif suggestive_score > 0.65:
                    await message.channel.send(f'⚡ **Suggestive content** detected!')
                else:
                    await message.channel.send(f'✅ **Safe!**')
            
            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)

client.run(os.getenv('DISCORD_TOKEN'), bot=False)
