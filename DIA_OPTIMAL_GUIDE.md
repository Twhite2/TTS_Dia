# 🎯 Dia TTS - Optimal Settings & Formatting Guide

## ⚙️ Updated Parameters (Fixed Issues)

### What Was Wrong
- ❌ **Temperature too high** (1.6-2.0) → Caused randomness, skipped words, robotic sound
- ❌ **Wrong token calculation** → Text too long for tokens = sped up audio
- ❌ **Over-complex formatting** → Multiple [S1] tags caused unnatural breaks

### New Optimal Settings

**From Official HuggingFace Docs:**
```python
# Default parameters work best!
max_new_tokens = calculated based on text length
guidance_scale = 3.0  # Default
temperature = 1.0-1.2 # MUCH lower for natural speech
```

**Updated Quality Modes:**

| Mode | Tokens | ~Audio Length | Temperature | Best For |
|------|--------|---------------|-------------|----------|
| **High Quality** | 3072 | ~35 seconds | 1.0 | Most natural, long narration |
| **Balanced** | 2048 | ~24 seconds | 1.2 | General use, good quality |
| **Fast** | 1024 | ~12 seconds | 1.3 | Quick tests, short clips |

**Key Formula:** `1 second of audio ≈ 86 tokens`

## 📝 Simplified Text Formatting

### ✅ RECOMMENDED: Simple & Natural

**For Single Speaker:**
```
[S1] Your entire text goes here. Use normal punctuation. Commas create natural pauses. Periods create longer pauses. Question marks add natural inflection? Use emotion tags sparingly (sighs) when needed. But mostly, just write naturally.
```

**Rules:**
- ✅ **ONE [S1] tag at the start** for single speaker
- ✅ **Use normal punctuation** (. , ! ? - creates natural pauses)
- ✅ **Emotion tags sparingly** (1-2 per paragraph max)
- ✅ **Keep it under 35 seconds** (split longer text)

### ❌ DON'T: Over-format

```
[S1] First sentence. [S1] Second sentence. [S1] Third sentence.
```
❌ Multiple [S1] tags break flow

```
Your text (laughs) with too (sighs) many emotion (gasps) tags everywhere.
```
❌ Too many non-verbals = artifacts

## 📖 Your Text - Properly Formatted

### Version 1: Minimal Formatting (RECOMMENDED)

**Part 1:**
```
[S1] You think the credits have rolled, then the sequel shows up at your door. Two years after I ended things, my ex-girlfriend tried to crawl back into my life. At first it was small: missed calls, a DM that went unread. I told myself it was over. I was wrong.
```

**Part 2:**
```
[S1] My phone buzzed. I looked down and the screen felt suddenly foreign. The message read: "You better find your God now because I'm going to fucking murder you." (gasps) Time slowed. My chest tightened like someone had taken a fist and squeezed. The woman who once whispered promises was now promising violence.
```

**Part 3:**
```
[S1] I didn't answer. I screenshot it, the words burned into pixels, then blocked her on everything. I called my brother and told him to come over. I changed the locks as if a little metal could keep a memory out.
```

**Part 4:**
```
[S1] That night I sat awake with the lights too bright, every creak a drumbeat. (sighs) Breakups leave scars, but some leave you watching shadows, waiting for a storm that one notification can summon.
```

### Version 2: No Emotion Tags (Most Natural)

**Part 1:**
```
[S1] You think the credits have rolled, then the sequel shows up at your door. Two years after I ended things, my ex-girlfriend tried to crawl back into my life. At first it was small: missed calls, a DM that went unread. I told myself it was over. I was wrong.
```

**Part 2:**
```
[S1] My phone buzzed. I looked down and the screen felt suddenly foreign. The message read: "You better find your God now because I'm going to fucking murder you." Time slowed. My chest tightened like someone had taken a fist and squeezed. The woman who once whispered promises was now promising violence.
```

**Part 3:**
```
[S1] I didn't answer. I screenshot it, the words burned into pixels, then blocked her on everything. I called my brother and told him to come over. I changed the locks as if a little metal could keep a memory out.
```

**Part 4:**
```
[S1] That night I sat awake with the lights too bright, every creak a drumbeat. Breakups leave scars, but some leave you watching shadows, waiting for a storm that one notification can summon.
```

## 🎬 Generation Strategy

### For Your Text (~200 words, ~60 seconds naturally)

**Option A: Split into 4 parts** (Recommended)
- Generate each part separately
- Each part: ~50 words = ~15 seconds
- Use "High Quality" mode (3072 tokens = 35s capacity)
- Stitch together in audio editor if needed

**Option B: Condense to fit**
- Edit down to ~120 words maximum
- Single generation with High Quality mode
- Stays within 35 second limit

**Option C: Two parts**
- Part 1: First two paragraphs
- Part 2: Last two paragraphs
- Each part uses full High Quality capacity

## 🎙️ How Dia Handles Punctuation (Built-in)

Dia **automatically** understands:
- **Periods (.)** → Natural pause, breath
- **Commas (,)** → Brief pause
- **Question marks (?)** → Rising inflection
- **Exclamation (!)** → Emphasis
- **Colons (:)** → Anticipatory pause
- **Em dashes (—)** → Dramatic pause
- **Ellipsis (...)** → Trailing off

**You don't need special tags!** Just write naturally.

## ✅ Available Emotion Tags (Use Sparingly)

**Safe to use (1-2 per paragraph max):**
- `(sighs)` - Resignation, tiredness
- `(gasps)` - Shock, surprise
- `(inhales)` - Anxiety, anticipation
- `(laughs)` - Joy, irony
- `(chuckle)` - Mild amusement
- `(clears throat)` - Nervousness
- `(whispers)` - Secrecy (may not work well)

**Avoid overuse** - causes audio artifacts!

## 🚫 Common Mistakes

### ❌ Wrong: Token Overload
```
[S1] [Very long 500-word story that needs 150+ seconds]
```
**Problem:** Exceeds 3072 token limit, forces speedup, causes robotic sound

**Fix:** Split into 3-4 parts

### ❌ Wrong: Multiple Speaker Tags
```
[S1] First sentence. [S1] Second sentence. [S1] Third.
```
**Problem:** Creates unnatural breaks, inconsistent voice

**Fix:** One [S1] at start, let punctuation handle pauses

### ❌ Wrong: Emotion Spam
```
[S1] I was scared (gasps) and worried (sighs) but determined (inhales) to continue (exhales).
```
**Problem:** Too many tags = glitchy audio

**Fix:** Max 1-2 per paragraph at key emotional moments

### ❌ Wrong: No Punctuation
```
[S1] This is a long sentence without any commas or periods it just keeps going and going
```
**Problem:** No natural pauses = rushed monotone speech

**Fix:** Use proper punctuation!

## 📊 Quick Reference Card

### For Your Typical Use Case

**Text Length:** 100-150 words  
**Quality Mode:** High Quality  
**Expected Time:** 30-40 seconds audio  
**Format:**  
```
[S1] Your naturally written text. With normal punctuation. Maybe one (sighs) emotion tag if really needed.
```

**Generation Time:**
- High Quality: ~60-120 seconds
- Balanced: ~30-60 seconds  
- Fast: ~20-40 seconds

## 🎯 TL;DR - What Changed

### Old (Broken):
- Temperature: 1.6-2.0 ❌ (too random)
- Multiple [S1] tags ❌ (breaks flow)
- Too many emotion tags ❌ (artifacts)

### New (Fixed):
- Temperature: 1.0-1.2 ✅ (natural)
- One [S1] at start ✅ (smooth)
- Normal punctuation ✅ (built-in pauses)
- Emotion tags sparingly ✅ (when needed)

## 🎉 Expected Results

With the new settings:
- ✅ **Natural pacing** - Respects punctuation, no rushing
- ✅ **Consistent voice** - No robotic shifts
- ✅ **Proper pronunciation** - No skipped words
- ✅ **Emotional expression** - Natural inflection from text
- ✅ **High quality** - Professional-grade output

---

**Remember:** Dia is smart! It understands natural language. You don't need to over-engineer it. Just write naturally with good punctuation, and let the model do its magic. 🎙️✨
