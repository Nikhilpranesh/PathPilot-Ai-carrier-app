#!/usr/bin/env python3
"""
Model training script for the Career Path Advisor.

This script trains and updates the ML models used for career recommendations.
It handles vectorization, model training, and model persistence.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
import json
import pickle

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.vectorizers import CareerVectorizer, AdvancedVectorizer
from core.text_cleaning import TextCleaner
from core.skill_extraction import SkillExtractor
from models.db import db, init_db
from models.models import Career, Skill
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ModelTrainer:
    """Handles training and updating of ML models."""

    def __init__(self, config: Config):
        self.config = config
        self.vectorizer = None
        self.advanced_vectorizer = None
        self.text_cleaner = TextCleaner()
        self.skill_extractor = SkillExtractor()

        # Ensure directories exist
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure necessary directories exist."""
        directories = ['models', 'vectors', 'logs', 'data/processed']
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)

    def load_training_data(self):
        """Load training data from database."""
        logger.info("Loading training data from database...")

        try:
            # Load careers and their descriptions
            careers = Career.query.all()
            career_descriptions = []
            career_ids = []

            for career in careers:
                # Combine title and description for better vectorization
                combined_text = f"{career.title} {career.description}"
                if career.required_skills:
                    skills_text = " ".join(career.required_skills)
                    combined_text += f" {skills_text}"

                career_descriptions.append(combined_text)
                career_ids.append(career.id)

            logger.info(f"Loaded {len(career_descriptions)} career descriptions")
            return career_descriptions, career_ids

        except Exception as e:
            logger.error(f"Error loading training data: {e}")
            raise

    def train_basic_vectorizer(self, career_descriptions, career_ids):
        """Train the basic TF-IDF vectorizer."""
        logger.info("Training basic TF-IDF vectorizer...")

        try:
            self.vectorizer = CareerVectorizer()
            self.vectorizer.fit_vectorizer(
                career_descriptions=career_descriptions,
                career_ids=career_ids,
                max_features=5000,
                min_df=2,
                max_df=0.95
            )

            # Save the trained vectorizer
            vectorizer_path = "models/career_vectorizer.pkl"
            self.vectorizer.save_vectorizer(vectorizer_path)
            logger.info(f"Basic vectorizer saved to {vectorizer_path}")

            return True

        except Exception as e:
            logger.error(f"Error training basic vectorizer: {e}")
            return False

    def train_advanced_vectorizer(self, career_descriptions, career_ids):
        """Train the advanced vectorizer with dimensionality reduction."""
        logger.info("Training advanced vectorizer with SVD...")

        try:
            self.advanced_vectorizer = AdvancedVectorizer()
            self.advanced_vectorizer.fit_vectorizer(
                career_descriptions=career_descriptions,
                career_ids=career_ids,
                max_features=5000,
                min_df=2,
                max_df=0.95,
                n_components=100  # Reduce to 100 dimensions
            )

            # Save the trained advanced vectorizer
            vectorizer_path = "models/advanced_vectorizer.pkl"
            self.advanced_vectorizer.save_vectorizer(vectorizer_path)
            logger.info(f"Advanced vectorizer saved to {vectorizer_path}")

            return True

        except Exception as e:
            logger.error(f"Error training advanced vectorizer: {e}")
            return False

    def evaluate_models(self):
        """Evaluate the trained models."""
        logger.info("Evaluating trained models...")

        try:
            # Basic evaluation metrics
            if self.vectorizer:
                feature_count = len(self.vectorizer.feature_names)
                vector_count = self.vectorizer.career_vectors.shape[0] if self.vectorizer.career_vectors is not None else 0
                logger.info(f"Basic vectorizer: {feature_count} features, {vector_count} career vectors")

            if self.advanced_vectorizer:
                feature_count = len(self.advanced_vectorizer.feature_names)
                vector_count = self.advanced_vectorizer.career_vectors.shape[0] if self.advanced_vectorizer.career_vectors is not None else 0
                reduced_dimensions = self.advanced_vectorizer.svd_components if hasattr(self.advanced_vectorizer, 'svd_components') else 'N/A'
                logger.info(f"Advanced vectorizer: {feature_count} features, {vector_count} career vectors, {reduced_dimensions} reduced dimensions")

            return True

        except Exception as e:
            logger.error(f"Error evaluating models: {e}")
            return False

    def generate_feature_importance(self):
        """Generate and save feature importance analysis."""
        logger.info("Generating feature importance analysis...")

        try:
            if not self.vectorizer:
                logger.warning("No vectorizer available for feature importance analysis")
                return False

            # Get top features by importance
            feature_importance = self.vectorizer.get_feature_importance(top_k=100)

            # Save feature importance to JSON
            importance_data = {
                'timestamp': datetime.now().isoformat(),
                'total_features': len(self.vectorizer.feature_names),
                'top_features': feature_importance
            }

            importance_path = "data/processed/feature_importance.json"
            with open(importance_path, 'w') as f:
                json.dump(importance_data, f, indent=2)

            logger.info(f"Feature importance saved to {importance_path}")
            return True

        except Exception as e:
            logger.error(f"Error generating feature importance: {e}")
            return False

    def save_model_metadata(self):
        """Save metadata about the trained models."""
        logger.info("Saving model metadata...")

        try:
            metadata = {
                'training_timestamp': datetime.now().isoformat(),
                'models_trained': [],
                'training_parameters': {
                    'max_features': 5000,
                    'min_df': 2,
                    'max_df': 0.95
                }
            }

            if self.vectorizer:
                metadata['models_trained'].append({
                    'name': 'basic_vectorizer',
                    'type': 'TF-IDF',
                    'features': len(self.vectorizer.feature_names),
                    'careers': len(self.vectorizer.career_ids) if self.vectorizer.career_ids else 0
                })

            if self.advanced_vectorizer:
                metadata['models_trained'].append({
                    'name': 'advanced_vectorizer',
                    'type': 'TF-IDF + SVD',
                    'features': len(self.advanced_vectorizer.feature_names),
                    'careers': len(self.advanced_vectorizer.career_ids) if self.advanced_vectorizer.career_ids else 0,
                    'reduced_dimensions': getattr(self.advanced_vectorizer, 'svd_components', 'N/A')
                })

            metadata_path = "models/training_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)

            logger.info(f"Model metadata saved to {metadata_path}")
            return True

        except Exception as e:
            logger.error(f"Error saving model metadata: {e}")
            return False

    def run_training(self):
        """Run the complete training pipeline."""
        logger.info("Starting model training pipeline...")

        try:
            # Load training data
            career_descriptions, career_ids = self.load_training_data()

            if not career_descriptions:
                logger.error("No training data available")
                return False

            # Train basic vectorizer
            if not self.train_basic_vectorizer(career_descriptions, career_ids):
                logger.error("Failed to train basic vectorizer")
                return False

            # Train advanced vectorizer
            if not self.train_advanced_vectorizer(career_descriptions, career_ids):
                logger.error("Failed to train advanced vectorizer")
                return False

            # Evaluate models
            if not self.evaluate_models():
                logger.error("Failed to evaluate models")
                return False

            # Generate feature importance
            self.generate_feature_importance()

            # Save metadata
            self.save_model_metadata()

            logger.info("Model training pipeline completed successfully!")
            return True

        except Exception as e:
            logger.error(f"Training pipeline failed: {e}")
            return False

def main():
    """Main function for command-line execution."""
    parser = argparse.ArgumentParser(description='Train ML models for Career Path Advisor')
    parser.add_argument('--config', default='development', choices=['development', 'production', 'testing'],
                       help='Configuration environment (default: development)')
    parser.add_argument('--force', action='store_true', help='Force retraining even if models exist')
    parser.add_argument('--evaluate-only', action='store_true', help='Only evaluate existing models')

    args = parser.parse_args()

    try:
        # Load configuration
        if args.config == 'development':
            config = Config()
        elif args.config == 'production':
            from config import ProductionConfig
            config = ProductionConfig()
        elif args.config == 'testing':
            from config import TestingConfig
            config = TestingConfig()

        # Initialize database
        from app import create_app
        app = create_app(config)

        with app.app_context():
            init_db(app)

            # Check if models exist
            models_exist = (
                os.path.exists("models/career_vectorizer.pkl") and
                os.path.exists("models/advanced_vectorizer.pkl")
            )

            if args.evaluate_only:
                if not models_exist:
                    logger.error("No models found for evaluation")
                    return 1

                logger.info("Evaluating existing models...")
                trainer = ModelTrainer(config)
                trainer.vectorizer = CareerVectorizer("models/career_vectorizer.pkl")
                trainer.advanced_vectorizer = AdvancedVectorizer("models/advanced_vectorizer.pkl")
                trainer.evaluate_models()
                return 0

            if models_exist and not args.force:
                logger.info("Models already exist. Use --force to retrain.")
                return 0

            # Run training
            trainer = ModelTrainer(config)
            success = trainer.run_training()

            return 0 if success else 1

    except Exception as e:
        logger.error(f"Training failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
