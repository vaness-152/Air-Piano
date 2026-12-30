
import os
import subprocess
import mido

# -----------------------------------
# 1. SET UP FOLDERS
# -----------------------------------

# Name of your downloaded SoundFont file
soundfont = "piano.sf2"

# Folder where all WAV files will be saved
output_folder = "piano_samples"

# Create the folder if it does not exist
os.makedirs(output_folder, exist_ok=True)


# -----------------------------------
# 2. DEFINE PIANO NOTES
# -----------------------------------

# MIDI note numbers:
# C4 = 60, C5 = 72
notes = {
    "C4": 60,
    "Cs4": 61,
    "D4": 62,
    "Ds4": 63,
    "E4": 64,
    "F4": 65,
    "Fs4": 66,
    "G4": 67,
    "Gs4": 68,
    "A4": 69,
    "As4": 70,
    "B4": 71,

    "C5": 72,
    "Cs5": 73,
    "D5": 74,
    "Ds5": 75,
    "E5": 76,
    "F5": 77,
    "Fs5": 78,
    "G5": 79,
    "Gs5": 80,
    "A5": 81,
    "As5": 82,
    "B5": 83
}


# -----------------------------------
# 3. CHECK SOUNDFONT
# -----------------------------------

if not os.path.exists(soundfont):
    print("SoundFont file not found!")
    print("Please put piano.sf2 in your project folder.")
    raise SystemExit


# -----------------------------------
# 4. GENERATE WAV FILES
# -----------------------------------

for note_name, note_number in notes.items():

    print("Generating:", note_name)

    # Create a new MIDI file
    midi = mido.MidiFile()

    # Create a MIDI track
    track = mido.MidiTrack()
    midi.tracks.append(track)

    # Select Acoustic Grand Piano (instrument 0)
    track.append(
        mido.Message(
            "program_change",
            channel=0,
            program=0,
            time=0
        )
    )

    # Start playing the note
    track.append(
        mido.Message(
            "note_on",
            channel=0,
            note=note_number,
            velocity=90,
            time=0
        )
    )

    # Stop playing the note after 2 seconds
    track.append(
        mido.Message(
            "note_off",
            channel=0,
            note=note_number,
            velocity=0,
            time=960
        )
    )

    # Allow time for the piano sound to fade
    track.append(
        mido.MetaMessage(
            "end_of_track",
            time=480
        )
    )

    # Save temporary MIDI file
    midi_file = note_name + ".mid"
    midi.save(midi_file)

    # Output WAV filename
    wav_file = os.path.join(
        output_folder,
        note_name + ".wav"
    )

    # Convert MIDI to WAV using FluidSynth
    command = [
        "fluidsynth",
        "-ni",
        "-F", wav_file,
        "-r", "44100",
        "-g", "0.8",
        soundfont,
        midi_file
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    # Check whether conversion succeeded
    if result.returncode == 0 and os.path.exists(wav_file):
        print("Successfully created:", wav_file)
    else:
        print("Error generating:", note_name)
        print(result.stderr)

    # Delete temporary MIDI file
    if os.path.exists(midi_file):
        os.remove(midi_file)


# -----------------------------------
# 5. FINISHED
# -----------------------------------

print("\nAll piano samples generated!")
print("Check the piano_samples folder.")
