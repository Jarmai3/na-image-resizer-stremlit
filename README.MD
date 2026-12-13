NA Image Resizer – Streamlit

NA Image Resizer is a Python-based image resizing application developed using Streamlit and Pillow.

The application provides a simple interface for uploading images, selecting image dimensions, resizing pictures, previewing results, and downloading images in different formats.

Features

- Upload JPG, JPEG, PNG, and WEBP images.
- Custom image dimensions.
- Predefined image size presets.
- Maintain original aspect ratio.
- Image preview.
- Download resized images.
- Export images as PNG, JPEG, and WEBP.
- Simple and user-friendly interface.
- Supports offline use after installing dependencies.

Technologies Used

- Python
- Streamlit
- Pillow (PIL)

Project Structure

image_resizer/
│
├── app.py
├── requirements.txt

Installation

1. Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate into the project folder:

cd image_resizer

3. Install the required packages:

pip install -r requirements.txt

4. Start the application:

streamlit run app.py

5. Open the application in your browser:

http://localhost:8501

How to Use

1. Upload an image.
2. Choose a predefined size or enter custom dimensions.
3. Enable or disable aspect ratio preservation.
4. Click Resize Image.
5. Preview the resized image.
6. Select your preferred download format.
7. Download your resized image.

Deployment

The application can be deployed for free using Streamlit Community Cloud.

Deployment steps:

1. Upload the project to GitHub.
2. Visit https://share.streamlit.io/
3. Connect your GitHub account.
4. Select your repository.
5. Choose "app.py" as the main application file.
6. Deploy your application.

Future Improvements

- Multiple image uploads.
- Batch image resizing.
- Image compression.
- Passport photograph maker.
- Background removal.
- Image cropping and rotation.
- Image format conversion.

Author

NA Tech Labs

License

This project is available for educational and personal use. Add a LICENSE file to specify the permissions for redistribution and commercial use.
