# Import gradio as gr for web UI; applied for modern interface.
import gradio as gr
# Import VoiceCore from core; applied for backend logic.
from core import VoiceCore
# Import os for file operations; applied for path handling.
import os

# Initialize VoiceCore instance; applied to use backend functions.
core = VoiceCore()

# Function to record and process audio; applied for recording workflow.
def record_and_process(duration):
    # Call record_audio; applied to capture input.
    filename = core.record_audio(duration)
    # Return status and waveform image; applied for UI update.
    return f"Recorded and enhanced: {filename}", gr.Image.update(value=f"{os.path.splitext(filename)[0]}.png")

# Function for text-to-speech; applied for synthesis workflow.
def text_to_speech(text, voice, speed, volume, filename):
    # Call text_to_speech; applied to generate audio.
    core.text_to_speech(text, filename, voice, speed, volume)
    # Call export_to_mp3; applied to convert format.
    core.export_to_mp3(filename.replace(".mp3", ".wav"), filename)
    # Return status; applied for UI feedback.
    return f"Saved as: {filename}"

# Function to get history; applied for displaying logs.
def get_history():
    # Call get_history; applied to fetch data.
    history = core.get_history()
    # Format history as string; applied for display.
    return "\n".join([f"{row[1]} - {row[2]} - {row[3]}" for row in history])

# Create Blocks interface; applied for UI layout.
with gr.Blocks() as demo:
    # Add Markdown header; applied for title.
    gr.Markdown("# System-Man-Voicing")
    # Create Row for layout; applied for columns.
    with gr.Row():
        # Create Column for recording; applied for sectioning.
        with gr.Column():
            # Slider for duration; applied for user input.
            duration = gr.Slider(1, 300, value=5, label="Recording Duration (seconds)")
            # Button for recording; applied for trigger.
            record_btn = gr.Button("Record")
            # Textbox for status; applied for feedback.
            output_text = gr.Textbox(label="Status")
            # Image for waveform; applied for preview.
            waveform = gr.Image(label="Waveform")
            # Bind button to function; applied for event handling.
            record_btn.click(record_and_process, inputs=duration, outputs=[output_text, waveform])
        # Create Column for TTS; applied for sectioning.
        with gr.Column():
            # Textbox for text input; applied for user input.
            text_input = gr.Textbox(label="Text to Speak")
            # Dropdown for voice; applied for selection.
            voice = gr.Dropdown(["male", "female"], value="male", label="Voice")
            # Slider for speed; applied for adjustment.
            speed = gr.Slider(50, 300, value=150, label="Speed (words/min)")
            # Slider for volume; applied for adjustment.
            volume = gr.Slider(0, 1, value=1.0, label="Volume")
            # Textbox for filename; applied for output name.
            filename = gr.Textbox(value="output.mp3", label="Output Filename")
            # Button for TTS; applied for trigger.
            tts_btn = gr.Button("Convert to Speech")
            # Textbox for TTS status; applied for feedback.
            tts_output = gr.Textbox(label="Output")
            # Bind button to function; applied for event handling.
            tts_btn.click(text_to_speech, inputs=[text_input, voice, speed, volume, filename], outputs=tts_output)
    # Create Row for history; applied for layout.
    with gr.Row():
        # Button for history; applied for trigger.
        history_btn = gr.Button("Show History")
        # Textbox for history display; applied for output.
        history_output = gr.Textbox(label="History")
        # Bind button to function; applied for event handling.
        history_btn.click(fn=get_history, outputs=history_output)

# Launch the Gradio app; applied to start server.
demo.launch()