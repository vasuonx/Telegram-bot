#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import subprocess
import shlex
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

# ---------- YOUR CREDENTIALS (hardcoded) ----------
OPENROUTER_API_KEY = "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"
OPENROUTER_MODEL = "openrouter/free"

TELEGRAM_BOT_TOKEN = "8960845151:AAECzJtPp9if5nb3y2JINI9eYvg0-rklGh8"
TELEGRAM_CHAT_ID = "8340778326"
# ---------------------------------------------------

RED = '\033[91m'
RESET = '\033[0m'
HEART = '♥️'

# ---------- ASCII Banner (same as before) ----------
BANNER = f"""
{RED}⠀⠀⢰⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⠀
⠀⠀⠈⡎⢣⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣻⢃⡀
⠀⠀⠀⡇⠀⢣⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⢟⣿⡷⡹⠁
⠀⠀⠀⢸⠀⠀⢧⠀⡷⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡴⢻⡤⠊⣠⢞⣴⡟
⠀⠀⠀⠈⡆⠀⠈⢆⠸⣱⠀⣴⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡠⣪⠔⠉⠀⣸⣵⣿⡿⠁
⠀⠀⠀⠀⠘⡄⠀⡎⢆⢣⣇⡆⡇⡴⡄⢀⡀⠀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣖⣩⠬⣀⣤⠶⠛⠉⠒⢉⣾⠃
⠀⠀⠀⠀⠀⠘⢆⠈⠈⢣⢿⠃⡇⡇⣇⢏⡇⢀⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣤⡴⣿⡿⠿⠒⠋⠉⣀⡈⠀⠀⠀⠀⡆⠀
⠀⠀⠀⠀⠀⠀⠀⠳⣄⠀⡈⠣⠳⡇⣿⢿⢷⣿⠃⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣾⠛⠉⣰⠿⣣⠐⠂⠉⠁⠀⠀⠀⠀⠒⠉⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⢷⣤⣐⣶⣼⣸⣿⣷⣿⣫⡄⠀⠀⠀⠀⠀⠀⣠⣾⢟⠉⠁⣠⡖⠶⠉⠀⠀⠀⠀⠀⠀⠀⠀⢠⠇⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢈⣑⣺⣍⡉⠀⢉⣻⣿⣤⠀⠀⠀⠀⢠⣾⠟⠁⠀⠀⣴⠻⣵⣒⠒⠤⢤⡤⢀⠀⠀⣤⠀⠁⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⣠⠖⠉⠁⠀⠀⠀⠉⣳⢼⡟⢯⣿⡇⠀⣠⣾⠟⠁⠀⠀⠀⣾⣿⣷⢄⠉⠻⢷⣒⠤⢄⡈⠙⠁⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⣼⣿⣶⣿⣿⣷⣶⣾⣷⣒⣠⣥⣉⠽⢟⡿⠟⠁⠀⠀⠀⠀⣼⣿⡿⡘⣆⠑⢄⠀⠀⡉⠱⠟⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⣀⣤⣶⣾⡿⣿⣛⣿⣟⠊⣉⣉⣉⡵⠀⡼⠷⠛⠉⠀⠀⠀⠀⠀⢀⣼⣿⡟⣇⣇⢮⢦⠀⡱⠤⠇⠀⢸⠀⠀⠀⠀⠀⠀⠀⠀
⢀⣤⠾⠛⠉⠁⠀⠀⠈⠻⣿⣶⣶⣿⣥⠞⠁⠀⠉⠉⠀⠒⠦⣤⣀⣠⣴⣿⣿⣿⣇⣿⡸⣼⠙⠃⠁⠀⠀⠀⠈⠀⠀⠀⠀⠀⠀⠀⠀
⠉⢠⠀⠀⢸⠀⠀⠀⠀⠀⣟⠛⠛⠙⣥⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣷⣷⣿⠚⠃⠀⠠⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠈⠀⠀⠀⠀⠀⠸⡄⡀⢠⠽⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⡿⠙⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢧⡀⢆⡀⢐⣤⣀⣀⣀⣈⡒⢄⠀⠀⠀⠹⣧⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣶⣭⣬⣯⡉⣭⡾⣶⣽⣂⣷⠀⢀⠀⠻⣧⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠒⠲⣤⣤⣼⣿⣿⠟⠁⢱⡀⠈⠢⠹⣿⣦⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⣿⡗⣿⣷⠍⠑⠺⣦⣀⡀⠀⠹⣿⣾⣷⢤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠁⠀⡩⠉⠀⢠⠀⠹⣿⣿⣿⣿⣿⣿⣿⣦⣉⠲⢄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⠀⠀⠀⠃⠀⠀⠘⠀⠀⢻⣿⣿⣿⣿⣿⣿⣿⣿⣷⣌⡛⢶⣤⡀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⣟⢿⣿⣿⣿⣿⣿⣯⡛⢿⣦⣌⠙⠷⣦⣄⡀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⡌⢻⣿⣿⠼⣯⠻⢿⣦⣈⢻⣷⣦⠠⠭⠟⠶⠄⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢿⡄⠹⣿⣶⣼⣧⢈⢯⠛⠛⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣶⣾⡏⠛⠛⢈⠉⠀⢰⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠀⠀⠀⠘⠀⠀⠈⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠐⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀{RESET}
"""

# ---------- Helper functions (Termux, OpenRouter) ----------
def termux_call(number):
    try:
        subprocess.run(['termux-telephony-call', 'call', number], check=True, timeout=10)
        return {"status": "success", "message": f"📞 Calling {number}..."}
    except Exception as e:
        return {"status": "error", "message": f"Call failed: {e}"}

def termux_sms(number, message):
    try:
        subprocess.run(['termux-sms-send', '-n', number, message], check=True, timeout=10)
        return {"status": "success", "message": f"✉️ SMS sent to {number}"}
    except Exception as e:
        return {"status": "error", "message": f"SMS failed: {e}"}

def ask_openrouter(prompt):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500
    }
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()
        else:
            return f"❌ OpenRouter error {response.status_code}"
    except Exception as e:
        return f"❌ API request failed: {str(e)}"

# ---------- Flask Web Server ----------
app = Flask(__name__)
CORS(app)

# HTML template with Three.js, microphone, speech, animations
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>3D AI Assistant</title>
    <style>
        body {
            margin: 0;
            overflow: hidden;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        #ui {
            position: absolute;
            bottom: 30px;
            left: 0;
            right: 0;
            text-align: center;
            z-index: 10;
            background: rgba(0,0,0,0.6);
            padding: 20px;
            backdrop-filter: blur(10px);
            border-radius: 30px;
            margin: 20px;
            color: white;
            pointer-events: auto;
        }
        button {
            background: #ff3366;
            border: none;
            color: white;
            font-size: 24px;
            padding: 12px 24px;
            border-radius: 50px;
            cursor: pointer;
            margin: 10px;
            transition: transform 0.2s, background 0.2s;
            box-shadow: 0 0 15px rgba(255,51,102,0.5);
        }
        button:hover {
            transform: scale(1.05);
            background: #ff5588;
        }
        .mic-btn {
            background: #ff3366;
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255,51,102,0.7); }
            70% { transform: scale(1.05); box-shadow: 0 0 0 15px rgba(255,51,102,0); }
            100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255,51,102,0); }
        }
        .command-btn {
            background: #33aaff;
            font-size: 18px;
            padding: 8px 16px;
        }
        #response {
            margin-top: 20px;
            font-size: 18px;
            background: rgba(0,0,0,0.7);
            display: inline-block;
            padding: 10px 20px;
            border-radius: 30px;
            max-width: 80%;
            word-wrap: break-word;
        }
        input {
            padding: 10px;
            border-radius: 30px;
            border: none;
            width: 60%;
            font-size: 16px;
            margin: 10px;
        }
        .status {
            font-size: 14px;
            margin-top: 10px;
            color: #ccc;
        }
        @media (max-width: 600px) {
            button { font-size: 18px; padding: 8px 16px; }
            #response { font-size: 14px; }
            input { width: 80%; }
        }
    </style>
</head>
<body>
    <div id="ui">
        <button id="micBtn" class="mic-btn">🎤 Speak</button>
        <div>
            <input type="text" id="textInput" placeholder="Or type your question...">
            <button id="sendBtn">Send</button>
        </div>
        <div>
            <button id="callBtn" class="command-btn">📞 Call</button>
            <button id="smsBtn" class="command-btn">✉️ SMS</button>
        </div>
        <div id="response">💬 Ask me anything...</div>
        <div class="status" id="status">Ready</div>
    </div>

    <!-- Three.js libraries -->
    <script type="importmap">
        {
            "imports": {
                "three": "https://unpkg.com/three@0.128.0/build/three.module.js"
            }
        }
    </script>

    <script type="module">
        import * as THREE from 'three';

        // ---------- 3D Scene ----------
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x050510);
        scene.fog = new THREE.FogExp2(0x050510, 0.008);

        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(0, 2, 5);
        camera.lookAt(0, 0, 0);

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.shadowMap.enabled = true;
        document.body.appendChild(renderer.domElement);

        // Lighting
        const ambientLight = new THREE.AmbientLight(0x404060);
        scene.add(ambientLight);
        const dirLight = new THREE.DirectionalLight(0xffffff, 1);
        dirLight.position.set(1, 2, 1);
        scene.add(dirLight);
        const backLight = new THREE.PointLight(0x3366ff, 0.5);
        backLight.position.set(0, 2, -2);
        scene.add(backLight);

        // Main 3D Object: a glowing, rotating torus knot with pulsing material
        const geometry = new THREE.TorusKnotGeometry(0.8, 0.25, 200, 32, 3, 4);
        const material = new THREE.MeshStandardMaterial({ color: 0xff3366, emissive: 0x441122, roughness: 0.3, metalness: 0.7 });
        const knot = new THREE.Mesh(geometry, material);
        knot.castShadow = true;
        knot.receiveShadow = false;
        scene.add(knot);

        // Particles
        const particleCount = 1500;
        const particlesGeometry = new THREE.BufferGeometry();
        const particlesPositions = new Float32Array(particleCount * 3);
        for (let i = 0; i < particleCount; i++) {
            particlesPositions[i*3] = (Math.random() - 0.5) * 40;
            particlesPositions[i*3+1] = (Math.random() - 0.5) * 20;
            particlesPositions[i*3+2] = (Math.random() - 0.5) * 20 - 10;
        }
        particlesGeometry.setAttribute('position', new THREE.BufferAttribute(particlesPositions, 3));
        const particlesMaterial = new THREE.PointsMaterial({ color: 0x88aaff, size: 0.08 });
        const particles = new THREE.Points(particlesGeometry, particlesMaterial);
        scene.add(particles);

        // Floating hearts (simple)
        const heartGeo = new THREE.SphereGeometry(0.05, 8, 8);
        const heartMat = new THREE.MeshStandardMaterial({ color: 0xff3366 });
        const hearts = [];
        for (let i = 0; i < 30; i++) {
            const heart = new THREE.Mesh(heartGeo, heartMat);
            heart.userData = { speed: 0.005 + Math.random() * 0.01, offset: Math.random() * Math.PI * 2 };
            heart.position.x = (Math.random() - 0.5) * 6;
            heart.position.y = (Math.random() - 0.5) * 3;
            heart.position.z = (Math.random() - 0.5) * 4 - 2;
            scene.add(heart);
            hearts.push(heart);
        }

        // Animation state for AI talking
        let isTalking = false;
        let talkTimer = null;
        let originalColor = 0xff3366;
        let originalEmissive = 0x441122;

        function animate() {
            requestAnimationFrame(animate);
            // Rotate knot
            knot.rotation.x += 0.01;
            knot.rotation.y += 0.015;
            knot.rotation.z += 0.005;
            
            // Pulsing when talking
            if (isTalking) {
                const scale = 1 + Math.sin(Date.now() * 0.01) * 0.1;
                knot.scale.set(scale, scale, scale);
                // Change color pulse
                const pulse = Math.sin(Date.now() * 0.015) * 0.3 + 0.7;
                knot.material.emissiveIntensity = 0.8 + pulse * 0.5;
            } else {
                knot.scale.set(1, 1, 1);
                knot.material.emissiveIntensity = 0.2;
            }
            
            // Rotate particles
            particles.rotation.y += 0.002;
            particles.rotation.x += 0.001;
            
            // Move hearts
            hearts.forEach(h => {
                h.position.y += Math.sin(Date.now() * h.userData.speed * 20) * 0.005;
            });
            
            renderer.render(scene, camera);
        }
        animate();

        // Function to trigger animation when AI speaks
        window.startTalkingAnimation = () => {
            if (talkTimer) clearTimeout(talkTimer);
            isTalking = true;
            talkTimer = setTimeout(() => {
                isTalking = false;
            }, 2000);
        };

        // ---------- Speech Recognition (Web Speech API) ----------
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        let recognition = null;
        if (SpeechRecognition) {
            recognition = new SpeechRecognition();
            recognition.lang = 'en-US';
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;
        }

        const micBtn = document.getElementById('micBtn');
        const textInput = document.getElementById('textInput');
        const sendBtn = document.getElementById('sendBtn');
        const responseDiv = document.getElementById('response');
        const statusDiv = document.getElementById('status');
        const callBtn = document.getElementById('callBtn');
        const smsBtn = document.getElementById('smsBtn');

        // Speech synthesis
        function speakText(text) {
            if (!window.speechSynthesis) return;
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            utterance.pitch = 1.1;
            utterance.voice = window.speechSynthesis.getVoices().find(v => v.lang === 'en-US') || null;
            window.speechSynthesis.cancel(); // stop previous
            window.speechSynthesis.speak(utterance);
            startTalkingAnimation();
        }

        // Send message to backend
        async function sendMessageToAI(message) {
            statusDiv.innerText = "🤔 Thinking...";
            responseDiv.innerText = "⏳ ...";
            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: message })
                });
                const data = await res.json();
                const reply = data.reply || "Sorry, no response.";
                responseDiv.innerHTML = `🤖 ${reply}`;
                statusDiv.innerText = "✅ AI replied";
                speakText(reply);
            } catch (err) {
                responseDiv.innerHTML = "❌ Network error";
                statusDiv.innerText = "Error";
            }
        }

        // Microphone
        if (recognition) {
            micBtn.onclick = () => {
                recognition.start();
                statusDiv.innerText = "🎙️ Listening...";
                micBtn.style.background = "#ff8888";
            };
            recognition.onresult = (event) => {
                const last = event.results.length - 1;
                const spoken = event.results[last][0].transcript;
                textInput.value = spoken;
                statusDiv.innerText = `🎤 You said: "${spoken}"`;
                sendMessageToAI(spoken);
                micBtn.style.background = "#ff3366";
            };
            recognition.onerror = (event) => {
                statusDiv.innerText = `Error: ${event.error}`;
                micBtn.style.background = "#ff3366";
            };
            recognition.onend = () => {
                statusDiv.innerText = "Ready";
                micBtn.style.background = "#ff3366";
            };
        } else {
            micBtn.disabled = true;
            micBtn.title = "Speech not supported";
            statusDiv.innerText = "Browser doesn't support speech recognition";
        }

        // Text send
        sendBtn.onclick = () => {
            const text = textInput.value.trim();
            if (text) sendMessageToAI(text);
            else statusDiv.innerText = "Please type something";
        };
        textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendBtn.click();
        });

        // Call button (prompt for number)
        callBtn.onclick = async () => {
            let number = prompt("Enter phone number (with country code):");
            if (!number) return;
            statusDiv.innerText = `📞 Calling ${number}...`;
            try {
                const res = await fetch('/api/call', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ number: number })
                });
                const data = await res.json();
                responseDiv.innerHTML = data.message;
                statusDiv.innerText = data.status;
                if (data.status === "success") speakText(`Calling ${number}`);
            } catch(err) {
                responseDiv.innerHTML = "Call failed";
            }
        };

        // SMS button
        smsBtn.onclick = async () => {
            let number = prompt("Enter phone number:");
            let msg = prompt("Enter message:");
            if (!number || !msg) return;
            statusDiv.innerText = `✉️ Sending SMS...`;
            try {
                const res = await fetch('/api/sms', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ number: number, message: msg })
                });
                const data = await res.json();
                responseDiv.innerHTML = data.message;
                statusDiv.innerText = data.status;
                if (data.status === "success") speakText(`SMS sent to ${number}`);
            } catch(err) {
                responseDiv.innerHTML = "SMS failed";
            }
        };

        // Resize handler
        window.addEventListener('resize', onWindowResize, false);
        function onWindowResize() {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_text = data.get('text', '')
    if not user_text:
        return jsonify({"reply": "Please say or type something."})
    reply = ask_openrouter(user_text)
    return jsonify({"reply": reply})

@app.route('/api/call', methods=['POST'])
def call():
    data = request.json
    number = data.get('number')
    if not number:
        return jsonify({"status": "error", "message": "Number required"})
    result = termux_call(number)
    return jsonify(result)

@app.route('/api/sms', methods=['POST'])
def sms():
    data = request.json
    number = data.get('number')
    message = data.get('message')
    if not number or not message:
        return jsonify({"status": "error", "message": "Number and message required"})
    result = termux_sms(number, message)
    return jsonify(result)

# ---------- Original Terminal Mode ----------
def local_mode():
    print(BANNER)
    print(f"{RED}🔥 Termux AI with OpenRouter – Full Red {HEART}{RESET}")
    print("Type 'help' for commands, 'exit' to quit.\n")
    while True:
        try:
            user_input = input(f"{RED}You{RESET}> ").strip()
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            # Reuse same command processor but simplified
            if user_input.lower().startswith('call '):
                parts = user_input.split()
                if len(parts) == 2:
                    res = termux_call(parts[1])
                    print(f"{RED}AI{RESET}> {res['message']}")
                else:
                    print(f"{RED}AI{RESET}> Usage: call 1234567890")
            elif user_input.lower().startswith('sms '):
                parts = user_input.split(maxsplit=2)
                if len(parts) == 3:
                    res = termux_sms(parts[1], parts[2])
                    print(f"{RED}AI{RESET}> {res['message']}")
                else:
                    print(f"{RED}AI{RESET}> Usage: sms 1234567890 Hello")
            elif user_input.lower() in ['help', '?']:
                print("""Commands: call <num>, sms <num> <msg>, help, exit""")
            else:
                reply = ask_openrouter(user_input)
                print(f"{RED}AI{RESET}> {reply}")
        except KeyboardInterrupt:
            print("\nExiting...")
            break

# ---------- Telegram Mode (unchanged) ----------
def telegram_mode():
    try:
        import telebot
    except ImportError:
        print("Install pytelegrambotapi: pip install pytelegrambotapi")
        return
