"""
Pipeline Orchestrator Module
Runs the complete data → validation → model → visualization pipeline
"""

import os
import sys
import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(name)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("orchestrator")

# Import pipeline modules
from data_pipeline import run_pipeline as run_data_pipeline
from data_validation import run_validation
from model import run_modeling
from visualize_static import generate_all_plots
from visualize_dashboard import export_dashboard_data


class PipelineOrchestrator:
    """Orchestrates the complete gold intelligence pipeline."""
    
    def __init__(self):
        self.results: Dict[str, Any] = {}
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    def log_step(self, step_name: str, status: str, message: str = ""):
        """Log a pipeline step."""
        symbol = "[OK]" if status == "success" else "[ERR]" if status == "error" else "[...]"
        logger.info(f"{symbol} [{step_name}] {status.upper()}: {message}")
    
    def run_step(self, step_name: str, step_func, *args, **kwargs) -> Any:
        """
        Run a single pipeline step with error handling.
        
        Args:
            step_name: Name of the step
            step_func: Function to execute
            *args, **kwargs: Arguments for the function
            
        Returns:
            Result of the function or None if failed
        """
        self.log_step(step_name, "running", "Starting...")
        step_start = time.time()
        
        try:
            result = step_func(*args, **kwargs)
            step_duration = time.time() - step_start
            self.results[step_name] = {
                "status": "success",
                "duration": step_duration,
                "result": result
            }
            self.log_step(step_name, "success", f"Completed in {step_duration:.2f}s")
            return result
        
        except Exception as e:
            step_duration = time.time() - step_start
            self.results[step_name] = {
                "status": "error",
                "duration": step_duration,
                "error": str(e)
            }
            self.log_step(step_name, "error", str(e))
            logger.exception(f"Error in {step_name}")
            return None
    
    def run_full_pipeline(self, skip_on_error: bool = False) -> Dict[str, Any]:
        """
        Run the complete pipeline.
        
        Args:
            skip_on_error: If True, continue to next step even if current fails
            
        Returns:
            Dict: Pipeline execution results
        """
        self.start_time = datetime.now()
        logger.info("="*60)
        logger.info("GOLD INTELLIGENCE PLATFORM - PIPELINE ORCHESTRATOR")
        logger.info(f"Started at: {self.start_time.isoformat()}")
        logger.info("="*60)
        
        # Step 1: Data Ingestion
        logger.info("\n" + "-"*40)
        logger.info("PHASE 1: DATA INGESTION")
        logger.info("-"*40)
        data = self.run_step("data_ingestion", run_data_pipeline)
        if data is None and not skip_on_error:
            logger.error("Data ingestion failed. Aborting pipeline.")
            return self._generate_report()
        
        # Step 2: Data Validation
        logger.info("\n" + "-"*40)
        logger.info("PHASE 2: DATA VALIDATION")
        logger.info("-"*40)
        is_valid, validation_report = self.run_step("data_validation", run_validation)
        if not is_valid:
            logger.warning("Data validation found issues. Review the report.")
            if not skip_on_error:
                logger.error("Validation failed. Aborting pipeline.")
                return self._generate_report()
        
        # Step 3: ML Modeling
        logger.info("\n" + "-"*40)
        logger.info("PHASE 3: ML MODELING")
        logger.info("-"*40)
        model_result = self.run_step("ml_modeling", run_modeling)
        if model_result is None and not skip_on_error:
            logger.error("ML modeling failed. Aborting pipeline.")
            return self._generate_report()
        
        # Step 4: Static Visualizations
        logger.info("\n" + "-"*40)
        logger.info("PHASE 4: STATIC VISUALIZATIONS")
        logger.info("-"*40)
        plots = self.run_step("static_visualization", generate_all_plots)
        
        # Step 5: Dashboard Export
        logger.info("\n" + "-"*40)
        logger.info("PHASE 5: DASHBOARD EXPORT")
        logger.info("-"*40)
        dashboard_data = self.run_step("dashboard_export", export_dashboard_data)
        
        self.end_time = datetime.now()
        return self._generate_report()
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate final pipeline report."""
        self.end_time = self.end_time or datetime.now()
        total_duration = (self.end_time - self.start_time).total_seconds()
        
        # Count successes and failures
        success_count = sum(1 for r in self.results.values() if r["status"] == "success")
        error_count = sum(1 for r in self.results.values() if r["status"] == "error")
        
        report = {
            "pipeline_status": "success" if error_count == 0 else "partial" if success_count > 0 else "failed",
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "total_duration_seconds": total_duration,
            "steps_completed": success_count,
            "steps_failed": error_count,
            "step_results": self.results
        }
        
        # Print summary
        logger.info("\n" + "="*60)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info("="*60)
        logger.info(f"Status: {report['pipeline_status'].upper()}")
        logger.info(f"Duration: {total_duration:.2f} seconds")
        logger.info(f"Steps completed: {success_count}/{len(self.results)}")
        
        logger.info("\nStep Results:")
        for step_name, result in self.results.items():
            status_symbol = "[OK]" if result["status"] == "success" else "[ERR]"
            logger.info(f"  {status_symbol} {step_name}: {result['status']} ({result['duration']:.2f}s)")
        
        logger.info("="*60)
        
        return report


def run_orchestrator(skip_on_error: bool = False) -> Dict[str, Any]:
    """
    Run the complete pipeline orchestration.
    
    Args:
        skip_on_error: If True, continue pipeline even if steps fail
        
    Returns:
        Dict: Pipeline execution results
    """
    orchestrator = PipelineOrchestrator()
    return orchestrator.run_full_pipeline(skip_on_error=skip_on_error)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Gold Intelligence Platform Pipeline Orchestrator")
    parser.add_argument("--skip-on-error", action="store_true", 
                        help="Continue pipeline even if steps fail")
    args = parser.parse_args()
    
    report = run_orchestrator(skip_on_error=args.skip_on_error)
    
    # Exit with appropriate code
    sys.exit(0 if report["pipeline_status"] == "success" else 1)
