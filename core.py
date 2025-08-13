# Import pyaudio for microphone recording; applied to capture audio input from hardware.
import pyaudio
# Import wave for handling WAV file format; applied to save raw audio data.
import wave
# Import librosa for audio loading and analysis; applied in enhancement and waveform generation.
import librosa
# Import noisereduce as nr for noise reduction; applied to clean audio by removing background noise.
import noisereduce as nr
# Import scipy.signal as signal for signal processing; applied in audio normalization.
import scipy.signal as signal
# Import numpy as np for numerical array operations; applied for math on audio signals.
import numpy as np
# Import pyttsx3 for text-to-speech; applied for offline TTS synthesis.
import pyttsx3
# Import AudioSegment from pydub for audio format conversion; applied to export to MP3.
from pydub import AudioSegment
# Import sqlite3 for database management; applied to store project history locally.
import sqlite3
# Import matplotlib.pyplot as plt for plotting; applied to generate waveform images.
import matplotlib.pyplot as plt
# Import os for file system operations; applied to manage paths and files.
import os
# Import datetime for timestamps; applied for history logging.
from datetime import datetime

# Define VoiceCore class; applied as the main backend for voice operations.
class VoiceCore:
    # Initialize the class; applied to set up TTS engine and database.
    def __init__(self):
        # Initialize pyttsx3 engine; applied for TTS functionality.
        self.engine = pyttsx3.init()
        # Connect to SQLite database 'history.db'; applied for local storage.
        self.conn = sqlite3.connect('history.db')
        # Call create_table method; applied to ensure history table exists.
        self.create_table()

    # Method to create history table if not exists; applied to structure data storage.
    def create_table(self):
        # Get cursor from connection; applied to execute SQL queries.
        cursor = self.conn.cursor()
        # Execute SQL to create table; applied to define history schema.
        cursor.execute('''CREATE TABLE IF NOT EXISTS history
                         (id INTEGER PRIMARY KEY, timestamp TEXT, text TEXT, filename TEXT)''')
        # Commit changes; applied to save the table creation.
        self.conn.commit()

    # Method to record audio; applied to capture mic input for up to 5 mins.
    def record_audio(self, duration=300, filename="recording.wav"):
        # Set chunk size; applied for buffer in audio streaming.
        chunk = 1024
        # Set sample format; applied for audio quality.
        sample_format = pyaudio.paInt16
        # Set channels to mono; applied for simple recording.
        channels = 1
        # Set sampling rate; applied for CD-quality audio.
        fs = 44100
        # Initialize PyAudio; applied to access audio hardware.
        p = pyaudio.PyAudio()
        # Open audio stream; applied for live input.
        stream = p.open(format=sample_format, channels=channels, rate=fs, frames_per_buffer=chunk, input=True)
        # Initialize frames list; applied to store audio data.
        frames = []
        # Print recording message; applied for user feedback.
        print("Recording... Press Ctrl+C to stop (max 5 mins).")
        # Try block for recording loop; applied to handle interruption.
        try:
            # Loop for duration; applied to capture chunks.
            for _ in range(0, int(fs / chunk * duration)):
                # Read chunk from stream; applied to get audio data.
                data = stream.read(chunk)
                # Append data to frames; applied to build recording.
                frames.append(data)
        # Except for KeyboardInterrupt; applied to stop on Ctrl+C.
        except KeyboardInterrupt:
            # Print stopped message; applied for user feedback.
            print("Recording stopped.")
        # Stop stream; applied to end recording.
        stream.stop_stream()
        # Close stream; applied to release resources.
        stream.close()
        # Terminate PyAudio; applied for cleanup.
        p.terminate()
        # Open WAV file for writing; applied to save audio.
        wf = wave.open(filename, 'wb')
        # Set channels; applied to match recording.
        wf.setnchannels(channels)
        # Set sample width; applied for audio format.
        wf.setsampwidth(p.get_sample_size(sample_format))
        # Set frame rate; applied for playback compatibility.
        wf.setframerate(fs)
        # Write frames; applied to save data.
        wf.writeframes(b''.join(frames))
        # Close WAV file; applied for file finalization.
        wf.close()
        # Call enhance_audio; applied to improve quality.
        self.enhance_audio(filename)
        # Return filename; applied for UI feedback.
        return filename

    # Method to enhance audio; applied to clean and normalize recording.
    def enhance_audio(self, filename):
        # Load audio with librosa; applied for signal data.
        y, sr = librosa.load(filename)
        # Reduce noise; applied for clarity.
        reduced_noise = nr.reduce_noise(y=y, sr=sr)
        # Normalize audio; applied to balance volume.
        normalized = signal.lfilter([1], [1, -0.95], reduced_noise)
        # Write enhanced audio; applied to overwrite original.
        librosa.output.write_wav(filename, normalized, sr)
        # Call generate_waveform; applied for visual preview.
        self.generate_waveform(filename)

    # Method to generate waveform; applied for visual representation.
    def generate_waveform(self, filename):
        # Load audio; applied for data.
        y, sr = librosa.load(filename)
        # Create figure; applied for plot size.
        plt.figure(figsize=(10, 4))
        # Plot waveform; applied for visualization.
        plt.plot(y)
        # Set title; applied for label.
        plt.title("Waveform")
        # Save plot; applied to create image.
        plt.savefig(f"{os.path.splitext(filename)[0]}.png")
        # Close plot; applied for resource cleanup.
        plt.close()

    # Method for text-to-speech; applied to convert text to audio.
    def text_to_speech(self, text, filename="output.mp3", voice="male", speed=150, volume=1.0):
        # Set speech rate; applied for speed control.
        self.engine.setProperty('rate', speed)
        # Set volume; applied for loudness control.
        self.engine.setProperty('volume', volume)
        # Get voices; applied for selection.
        voices = self.engine.getProperty('voices')
        # Set voice to male; applied if chosen.
        if voice.lower() == "male":
            self.engine.setProperty('voice', voices[0].id)
        # Set voice to female; applied if chosen.
        else:
            self.engine.setProperty('voice', voices[1].id)
        # Save TTS to file; applied for audio generation.
        self.engine.save_to_file(text, filename)
        # Run and wait; applied to execute TTS.
        self.engine.runAndWait()
        # Call save_history; applied to log action.
        self.save_history(text, filename)

    # Method to save history; applied to record TTS actions.
    def save_history(self, text, filename):
        # Get cursor; applied for SQL.
        cursor = self.conn.cursor()
        # Get timestamp; applied for logging.
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Insert data; applied to add record.
        cursor.execute("INSERT INTO history (timestamp, text, filename) VALUES (?, ?, ?)",
                       (timestamp, text, filename))
        # Commit; applied to save.
        self.conn.commit()

    # Method to get history; applied to retrieve logs.
    def get_history(self):
        # Get cursor; applied for SQL.
        cursor = self.conn.cursor()
        # Select all; applied for fetch.
        cursor.execute("SELECT * FROM history")
        # Return rows; applied for UI display.
        return cursor.fetchall()

    # Method to export to MP3; applied for audio conversion.
    def export_to_mp3(self, wav_file, mp3_file):
        # Load WAV; applied for conversion.
        audio = AudioSegment.from_wav(wav_file)
        # Export as MP3; applied for final output.
        audio.export(mp3_file, format="mp3")

    # Destructor; applied for cleanup.
    def __del__(self):
        # Close connection; applied to release resources.
        self.conn.close()