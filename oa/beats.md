Here is the complete problem description for the **"Consistent Version"** (Polyphonic) of the exercise.

This version fixes the logical inconsistency you identified. It treats instruments as **independent tracks** (polyphony) rather than forcing them into a single global grid.

---

### **Problem: Polyphonic Rhythm Parser**

**Goal:** Convert sequencer patterns (beats) from multiple instruments into a linear stream of musical note notations, preserving the true duration of each instrument's notes regardless of what other instruments are doing.

#### **Part 1: The Core Logic (Per Instrument)**

For each instrument, parse its string to calculate note durations based on the **Total Track Length**.

* **Input Format:** `"[name] [1/0] [1/0] ..."`
* `name`: The instrument identifier.
* `1`: A Note Onset (attack).
* `0`: A Sustain (hold).


* **Duration Rule:**
* The duration of a note is the number of beats from a `1` until the **next `1**` in that *same* instrument's track, or the **end of the string**.
* *Note:* The actions of other instruments do **not** affect this duration.


* **Notation Value:**
* `Value = Total_String_Length / Duration`
* Example: If Total Length is 16 and a note lasts 4 beats: . Output: `name4`.



#### **Part 2: The Timeline Merge**

Combine all instruments into a single chronological output string.

* **Sorting Rules:**
1. **Start Time:** Sort all notes by the beat index where they begin.
2. **Instrument Name:** If two notes start at the same beat, sort them alphabetically by instrument name (A-Z).


* **Formatting:**
* Join all events with a single space.
* Do **not** use brackets `[]` to group simultaneous notes; simply list them side-by-side (e.g., `a4 b2`).



#### **Part 3: Chord Grouping**

Produce the same chronological stream as Part 2, but group instruments that start at the **same beat** into a chord notation.

* **Grouping Rule:**
  * If two or more instruments start on the same beat, replace their individual entries with `[name1,name2,...]N`.
  * Names inside the brackets are sorted **alphabetically (A-Z)**.
  * `N` is the notation value of the **alphabetically-first** instrument in the group.

* **No simultaneous onset:** emit the note individually, same as Part 2.


---

### **Test Cases**

#### **Case 1: The "Consistent" Example**

* **Input:**
* `"a 1 0 1 1"`
* `"b 0 0 1 0"`


* **Logic:**
* **Track A:**
* Beat 0: Starts. Ends at Beat 2. Duration 2. (4/2 = **2**)  `a2`
* Beat 2: Starts. Ends at Beat 3. Duration 1. (4/1 = **4**)  `a4`
* Beat 3: Starts. Ends at Beat 4. Duration 1. (4/1 = **4**)  `a4`


* **Track B:**
* Beat 2: Starts. Ends at Beat 4 (End of string). Duration 2. (4/2 = **2**)  `b2`




* **Sort:**
* Beat 0: `a2`
* Beat 2: `a4`, `b2` (Both start at 2. 'a' comes before 'b').
* Beat 3: `a4`


* **Part 2 Target Output:** `"a2 a4 b2 a4"`
* **Part 3 Target Output:** `"a2 [a,b]4 a4"`  *(value from `a`, the first alphabetically)*

#### **Case 2: Complex Polyphony**

* **Input:**
* `"kick 1 0 0 0 1 0 0 0"` (Total 8)
* `"hat 1 1 1 1 1 1 1 1"`  (Total 8)


* **Logic:**
* **Kick:**
* Beat 0: Duration 4 (ends at 4). Value .  `kick2`
* Beat 4: Duration 4 (ends at 8). Value .  `kick2`


* **Hat:**
* Beat 0,1,2...: Each duration 1. Value .  `hat8` (x8 times)




* **Part 2 Target Output:**
`"hat8 kick2 hat8 hat8 hat8 hat8 kick2 hat8 hat8 hat8"`
*(Note: At beat 0 and beat 4, 'hat' comes before 'kick' alphabetically)*

* **Part 3 Target Output:**
`"[hat,kick]8 hat8 hat8 hat8 [hat,kick]8 hat8 hat8 hat8"`
*(value from `hat`, the first alphabetically)*

---

### **Your Task**

Write a function (e.g., `parse_rhythm`) that accepts a list of strings and returns the single formatted output string.

```python
def parse_rhythm(tracks):
    # Your code here
    pass

# Test
inputs = ["a 1 0 1 1", "b 0 0 1 0"]
print(parse_rhythm(inputs))
# Should print: "a2 a4 b2 a4"

```
