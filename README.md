# Project : AI-based Attendance System built for students and teachers for easy attendance take-in

## Image Processing & Recognition Pipeline

```
Camera → RGB array → HOG face detection → 68-point landmarks & alignment
       → ResNet 128-d embedding → Linear SVM (one-vs-one) → Distance check → Attendance
```

### 1. Image Capture
The image is captured through the camera using **Streamlit** and converted into an **RGB NumPy array**. This is the only explicit pre-processing step in the pipeline.

### 2. Face Detection (HOG)
**dlib** detects faces using **HOG (Histogram of Oriented Gradients)**, which captures the shapes and edges of a face and outputs a bounding box around each detected face.

### 3. Face Alignment (68 Facial Landmarks)
The recognition model expects faces in a standard format, like a passport photo: eyes, nose, mouth and jaw in consistent positions. Raw photos rarely look like that. A student's face might sit in a corner of the frame or be small because they are far from the camera. A HOG box alone isn't enough, so dlib's **shape predictor** marks **68 landmark points** (eyes, eyebrows, nose, mouth, jawline). These points are used to rotate, scale and crop the face into a standard aligned image without distorting the actual facial features.

### 4. Face Embedding (ResNet)
The aligned face is passed through dlib's pretrained **ResNet-based face recognition model** (`dlib_face_recognition_resnet_model_v1`). It is a ResNet-34-style network with 29 convolutional layers and half the filters per layer, and it reaches **99.38% accuracy on the LFW benchmark**. It converts each face into a **128-dimensional embedding**, a numeric "barcode" for that face, which is stored in our database. The model was trained with metric learning, so photos of the same person produce embeddings that are close together.

### 5. Classification (Linear SVM, One-vs-One)
We train a **linear SVM** on the stored 128-d embeddings. It learns maximum-margin boundaries between students, and a new face's embedding is assigned to the most likely student.

- A linear SVM is a binary classifier, so it can only separate two classes at a time.
- To handle **N students**, the **one-vs-one** strategy trains one small SVM for every pair of students: **N(N−1)/2 classifiers** in total.
- A new embedding is passed through all pairwise classifiers. Each casts a vote for the student it considers more likely, and the student with the **most votes** is the predicted class.

### 6. Unknown Face Rejection (Distance Threshold)
One-vs-one voting always produces exactly one winner, but not necessarily the *correct* one. A stranger's face still gets votes, and someone still wins. To prevent false attendance, we compute the **Euclidean distance** between the new embedding and the predicted student's stored embedding. If the distance is **greater than 0.6**, the face is rejected as **unknown**.

### Limitations
- There is **no explicit handling of brightness, lighting or blur** during capture. HOG may normalize image contrast slightly internally, but the pipeline has no dedicated step for these issues. Poor lighting or blurry images can reduce accuracy.

## Voice processing pipeline


## App link : 
```
 https://facein-main.streamlit.app
```


## Visualise the project on : 
```
https://gitdiagram.com/sagnickdey427/ai_based_attendance_system
```
