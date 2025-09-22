# Cold Email Generator

**AI-powered desktop tool for generating personalized cold emails with resume attachments and bulk sending capabilities.**

## 🚀 Features

- **Offline AI Integration**: Works with LLM Studio for local AI-powered email generation
- **Multiple Email Tones**: Formal, friendly, persuasive, professional, and enthusiastic options
- **Bulk Email Support**: Import recipients from CSV files
- **Resume Attachment**: Attach PDF resumes automatically
- **Enhanced Timeout Handling**: Robust retry logic for slow AI responses
- **Progress Tracking**: Visual feedback during long operations
- **SMTP Integration**: Send emails directly through Gmail or other SMTP providers

## 📋 Requirements

- Python 3.7+
- LLM Studio running locally (default: http://127.0.0.1:1234)
- Gmail account with App Password (for email sending)

## 🛠️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/cold-email-generator.git
cd cold-email-generator
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python coldemail_offline_version.py
```

## 📦 Dependencies

```
tkinter (included with Python)
requests
smtplib (included with Python)
```

Create `requirements.txt`:
```
requests>=2.25.0
```

## 🔧 Setup

### LLM Studio Configuration
1. Install and run LLM Studio on your machine
2. Load your preferred language model
3. Ensure it's running on `http://127.0.0.1:1234` (or update the URL in Settings)

### Email Configuration
1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password: [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Use your email and the App Password in the application

## 💡 Usage

1. **Configure Settings**: Set your LLM Studio API URL and timeout preferences
2. **Enter Email Details**: Add sender email, password, and recipient(s)
3. **Set Requirements**: Specify job/company requirements and choose tone/length
4. **Generate Email**: Click "Generate Email" and wait for AI to create content
5. **Attach Resume**: Optionally load a PDF resume
6. **Send Email**: Review and send to recipients

### Bulk Sending
- Create a CSV file with email addresses in the first column
- Use "Load from CSV" button to import multiple recipients
- The app will send personalized emails to each recipient

## ⚙️ Configuration Options

- **API Timeout**: Adjust timeout duration (default: 120 seconds)
- **SMTP Server**: Configure email server settings
- **API Method**: Choose between completions, chat/completions, or generate endpoints
- **Model Name**: Specify the AI model to use

## 🐛 Troubleshooting

### Common Issues

**"Connection timeout"**
- Increase API timeout in Settings (try 180-300 seconds)
- Check if LLM Studio is running and responding
- Verify the API URL is correct

**"Authentication failed"**
- Use App Password instead of regular Gmail password
- Enable 2-factor authentication first
- Check SMTP server settings (Gmail: smtp.gmail.com:587)

**"Email generation failed"**
- Ensure LLM Studio has a model loaded
- Try different API methods in Settings
- Check LLM Studio console for errors

### Performance Tips
- Use shorter prompts for faster generation
- Choose "short" length for quicker responses
- Close other applications to free up system resources

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 👥 Authors

- **Chirag Solanki** - Lead Developer
- **Charinee Pandaw** - Co-Developer  
- **Ayushi Tailor** - Co-Developer

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🛡️ Security Notice

- Never commit passwords or API keys to the repository
- Use App Passwords for Gmail authentication
- Keep your LLM Studio instance secure and local

## 🔄 Version History

- **v3.0** - Enhanced timeout handling, retry logic, progress tracking
- **v2.0** - Added bulk email support, resume attachments
- **v1.0** - Initial release with basic AI email generation

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Open an issue on GitHub
3. Ensure LLM Studio is properly configured and running

---

**Note**: This application is designed for legitimate job search and professional networking purposes. Please use responsibly and in accordance with email service provider terms of service.
