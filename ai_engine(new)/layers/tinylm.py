import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import logging

logger = logging.getLogger("CalyX-TinyLM")

class TinyLMEngine:
    def __init__(self, model_id: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"):
        self.model_id = model_id
        self.tokenizer = None
        self.model = None
        self.pipe = None
        self.is_loaded = False

    def load_model(self):
        """
        Loads the model. This might take time and requires internet for the first run.
        """
        logger.info(f"🔄 Loading model: {self.model_id}...")
        print(f"Loading {self.model_id}...")
        try:
            logger.info("📥 Downloading/Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)
            logger.info("✅ Tokenizer loaded")
            
            logger.info("📥 Downloading/Loading model weights...")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_id, 
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else "cpu"
            )
            device = "GPU" if torch.cuda.is_available() else "CPU"
            logger.info(f"✅ Model loaded on {device}")
            
            logger.info("⚙️ Creating text generation pipeline...")
            self.pipe = pipeline(
                "text-generation", 
                model=self.model, 
                tokenizer=self.tokenizer,
                max_new_tokens=128,  # Reduced for faster responses
                do_sample=True,
                temperature=0.7,
                top_k=30,  # Reduced for faster sampling
                top_p=0.9,
                num_beams=1,  # Greedy decoding for speed
                early_stopping=True
            )
            logger.info("✅ Pipeline created successfully")
            self.is_loaded = True
            logger.info("🎉 Model fully loaded and ready!")
            print("Model loaded successfully.")
        except Exception as e:
            logger.error(f"❌ Error loading model: {e}")
            self.is_loaded = False

    def generate_response(self, prompt: str, context: str = "") -> str:
        if not self.is_loaded:
            logger.warning("⚠️ Attempted to generate response but model not loaded")
            return "AI Model not loaded. Please check server logs."

        logger.info(f"💭 Generating response for prompt: '{prompt[:50]}...'")

        # Construct a prompt suitable for a chat model
        system_prompt = (
            "You are an intelligent calendar assistant. "
            "Help the user schedule meetings, manage tasks, and detect conflicts. "
            "Keep responses concise and helpful. Answer in 1-2 sentences max."
        )
        
        full_prompt = f"<|system|>\n{system_prompt}</s>\n<|user|>\nContext: {context}\n{prompt}</s>\n<|assistant|>\n"
        
        try:
            import time
            start = time.time()
            logger.info("🔄 Running LLM inference...")
            outputs = self.pipe(full_prompt)
            inference_time = (time.time() - start) * 1000
            logger.info(f"✅ Inference complete in {inference_time:.2f}ms")
            
            generated_text = outputs[0]['generated_text']
            # Extract only the assistant's response
            response = generated_text.split("<|assistant|>\n")[-1]
            logger.info(f"📝 Generated response: '{response[:100]}...'")
            return response.strip()
        except Exception as e:
            logger.error(f"❌ Error generating response: {e}")
            return f"Error generating response: {e}"

    def analyze_complex_intent(self, text: str) -> str:
        """
        Uses the LLM to understand complex intents that regex failed on.
        """
        logger.info(f"🔍 Analyzing complex intent for: '{text[:50]}...'")
        prompt = f"Extract the intent, date, time, and participants from this text: '{text}'. Format as JSON."
        return self.generate_response(prompt)
