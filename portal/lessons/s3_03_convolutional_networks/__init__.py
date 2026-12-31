"""
Lesson 3.3: Convolutional Neural Networks
Flask Blueprint for the CNN lesson, from Dense networks on images to malware as images.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s3_03",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s3_03"
LESSON_TITLE = "Convolutional Neural Networks"

STEPS = [
    {"id": 0, "title": "Why Dense Fails on Images",
     "sub": "Move or shuffle a digit and see which network notices",         "icon": "flatten-fail"},
    {"id": 1, "title": "Conv2D and MaxPooling",
     "sub": "Slide one small filter over an image and keep the best match",  "icon": "conv-filter"},
    {"id": 2, "title": "Build and Train a CNN",
     "sub": "Draw a digit and follow it through a working network",          "icon": "cnn-stack"},
    {"id": 3, "title": "Malware as Images",
     "sub": "Bytes as pixels: what a picture knows that a hash does not",    "icon": "binary-image"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A Dense network and a CNN are both trained on centred digits. Then every test digit moves 3 pixels to the right. What happens?",
        "options": [
            "Neither changes, because the digits are still the same",
            "The CNN fails, because its filters are too small",
            "The Dense network falls below half, the CNN loses less",
            "Both networks fall to guessing",
        ],
        "answer": 2,
        "explanation": "In the lab the Dense network drops from 0.907 to 0.465 and the CNN from 0.969 to 0.729. The filters still find the strokes in their new place. The CNN suffers too, because its last layers are Dense and expect the digit near the centre.",
    },
    {
        "q": "You shuffle the pixels of all images in the same way and train again. The Dense network scores as well as before. What does that show?",
        "options": [
            "It never used which pixels are neighbours",
            "It has learned to undo the shuffle",
            "The shuffle was too weak",
            "Shuffled images are easier to learn",
        ],
        "answer": 0,
        "explanation": "To a Dense layer an image is a list of 784 numbers, and any fixed order is as good as another. The CNN falls from about 0.97 to about 0.88, because its 3 &times; 3 filters need real neighbours.",
    },
    {
        "q": "<code>Conv2D(32, (3, 3))</code> on a grey image has 320 parameters. A Dense layer with 32 neurons has 25,120. Why is the difference so large?",
        "options": [
            "A convolution stores its weights in a compressed form",
            "A convolution looks at only a part of the image",
            "A Dense layer needs a weight for each colour",
            "Each filter uses the same nine weights at every position",
        ],
        "answer": 3,
        "explanation": "This is <strong>weight sharing</strong>. A filter has nine weights and one bias, so 32 filters have 320 parameters, however large the image is. Each Dense neuron has its own weight for each of the 784 pixels, plus one bias.",
    },
    {
        "q": "What does <code>MaxPooling2D((2, 2))</code> do with a feature map of 26 &times; 26?",
        "options": [
            "It averages the map and adds new weights",
            "It keeps the largest value of each 2 &times; 2 block and returns 13 &times; 13",
            "It removes the two outer rows and returns 24 &times; 24",
            "It removes values at random to prevent overfitting",
        ],
        "answer": 1,
        "explanation": "Pooling has no weights. It keeps the strongest match of each block and forgets the exact place, which saves work and tolerates small shifts. Removing values at random is dropout, and losing the outer rows is what a filter without padding does.",
    },
    {
        "q": "The CNN of the lab has 225,034 parameters. Which layer holds most of them?",
        "options": [
            "The first convolution, because it reads the image",
            "The second convolution, because it has 64 filters",
            "The Dense layer after <code>Flatten</code>",
            "The two pooling layers together",
        ],
        "answer": 2,
        "explanation": "<code>Flatten</code> delivers 1,600 values, and each of the 128 neurons has a weight for every one of them: 204,928 parameters, 91% of the total. The two convolutions hold 320 and 18,496. Pooling holds none.",
    },
    {
        "q": "A known malware sample arrives with one byte changed, and a second one arrives packed. What can a CNN on byte images add to a hash list?",
        "options": [
            "It is likely to recognise the changed sample; the packed one can still look like noise",
            "It recognises both, because it unpacks files before it reads them",
            "Nothing: a hash finds both samples",
            "It recognises only the packed one, because noise is easy to learn",
        ],
        "answer": 0,
        "explanation": "Both samples have a new hash, so the list misses both. One changed byte leaves the picture almost the same. Packing replaces the picture of the original with noise. That is the case for unpacking and for a sandbox, which watches what the file does.",
    },
]


CHALLENGES = {
    0: {
        "q": "A customer wants to train a CNN on a table of firewall features: port, bytes sent, duration, hour. What do you tell them?",
        "a": "A CNN gains from <strong>neighbours</strong>. In an image, the pixel next to a pixel belongs to the same stroke. In this table the order of the columns is arbitrary: you could swap port and hour, and the row would mean the same. Think of the shuffle test: without real neighbours, a filter has nothing to find. Trees or a Dense network fit better. A CNN becomes interesting when the order carries meaning, as in the raw bytes of a file or packet.",
    },
    1: {
        "q": "<code>Conv2D(32, (3, 3))</code> turns a 28 &times; 28 image into 32 maps of 26 &times; 26. How many parameters does it need, and how many would a Dense layer need to fill only one of these maps?",
        "a": "The convolution: 3 &times; 3 weights + 1 bias = 10 for each filter, times 32 = <strong>320 parameters</strong> for all 32 maps. One map has 26 &times; 26 = 676 values, so a Dense layer needs 676 neurons: 784 &times; 676 + 676 = <strong>530,660 parameters</strong>, for a single map. The difference is weight sharing: the filter uses the same ten numbers at all 676 positions.",
    },
    2: {
        "q": "The CNN reaches 0.969, the Dense network 0.907. For which customer is the slower CNN worth it, and for which is it not?",
        "a": "Turn the points into cases. The errors fall from about 9% to about 3%. With 1 million items a day, that is <strong>about 62,000 fewer wrong answers every day</strong>, and hardly anyone would accept the simpler model. With 50 items a day it is about three, and a person can correct those. So ask for the volume, and for the cost of one mistake. A missed attack may justify the better model even at a small volume.",
    },
    3: {
        "q": "A malware analyst asks: 'We block by file hash. Why should we care about pictures of files?' Answer in three sentences, and name one weakness of your own method.",
        "a": "A hash answers one question: is this <strong>exactly</strong> the same file? One changed byte is enough to escape it, and attackers rebuild their files all the time. A model on byte images asks whether a file has the <strong>structure of a known family</strong>, so it can recognise a version nobody has seen before. The weakness: a packed file looks like noise, and clean files are flagged by mistake. So it works next to hashes, signatures and a sandbox, not instead of them.",
    },
}

_base = "curriculum/stage3_neural_networks/03_convolutional_networks"

MATERIALS = {
    0: [("lecture", "Why Dense Fails on Images", f"{_base}/1_why_dense_fails_on_images/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_why_dense_fails_on_images/handson.md"),
        ("solution", "Solution", f"{_base}/1_why_dense_fails_on_images/solution_why_dense_fails_on_images.py")],
    1: [("lecture", "Conv2D and MaxPooling", f"{_base}/2_conv_and_pooling/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_conv_and_pooling/handson.md"),
        ("solution", "Solution", f"{_base}/2_conv_and_pooling/solution_conv_and_pooling.py")],
    2: [("lecture", "Build and Train a CNN", f"{_base}/3_build_and_train_cnn/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_build_and_train_cnn/handson.md"),
        ("solution", "Solution", f"{_base}/3_build_and_train_cnn/solution_build_and_train_cnn.py")],
    3: [("lecture", "Malware as Images", f"{_base}/4_malware_visualisation_context/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_malware_visualisation_context/handson.md"),
        ("solution", "Solution", f"{_base}/4_malware_visualisation_context/solution_malware_visualisation_context.py")],
}


def base_ctx(step_num):
    return {
        "steps": STEPS,
        "current": step_num,
        "challenge": CHALLENGES[step_num],
        "lesson_id": LESSON_ID,
        "lesson_title": LESSON_TITLE,
        "url_prefix": f"/lesson/{LESSON_ID}",
        "materials": MATERIALS.get(step_num, []),
        "quiz_count": len(QUIZ),
        "is_quiz": False,
    }


@bp.route("/")
def index():
    return render_template("s3_03/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s3_03/step_{n:02d}.html", **base_ctx(n))


@bp.route("/quiz")
def quiz():
    return render_template(
        "quiz.html",
        steps=STEPS,
        current=len(STEPS) - 1,
        lesson_id=LESSON_ID,
        lesson_title=LESSON_TITLE,
        url_prefix=f"/lesson/{LESSON_ID}",
        quiz=QUIZ,
        quiz_count=len(QUIZ),
        is_quiz=True,
    )
