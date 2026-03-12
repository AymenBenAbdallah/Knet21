"""
Session logger for Kanet21.

Logs all parameters used to generate sounds, allowing exact reproduction later.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from os import path, makedirs


class SessionLogger:
    """
    Logs all sound generation parameters for reproducibility.
    
    Usage:
        logger = SessionLogger("my_session")
        logger.log_tone(root=440, moods=["dark"], intensity=0.7, frequency=220.0)
        logger.log_wave(wave_type="harmonic", frequency=440, duration=2.0)
        logger.save()
    """
    
    def __init__(
        self,
        session_name: Optional[str] = None,
        output_dir: str = "sessions",
    ) -> None:
        """
        Initialize the session logger.
        
        :param session_name: Name for this session. If None, uses timestamp.
        :param output_dir: Directory to save session logs.
        """
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_name = session_name or f"session_{self.timestamp}"
        self.output_dir = output_dir
        
        self.entries: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {
            "session_name": self.session_name,
            "created_at": datetime.now().isoformat(),
            "sample_rate": None,
            "root_frequency": None,
        }
    
    def set_metadata(
        self,
        sample_rate: int,
        root_frequency: float,
        **kwargs: Any,
    ) -> None:
        """
        Set session-level metadata.
        
        :param sample_rate: Sample rate in Hz.
        :param root_frequency: Root frequency for the session.
        :param kwargs: Additional metadata.
        """
        self.metadata["sample_rate"] = sample_rate
        self.metadata["root_frequency"] = root_frequency
        self.metadata.update(kwargs)
    
    def log_tone(
        self,
        moods: Any,
        intensity: float,
        result_frequency: float,
        **kwargs: Any,
    ) -> int:
        """
        Log a get_tone() call.
        
        :param moods: Mood(s) used.
        :param intensity: Intensity value (0.0 to 1.0).
        :param result_frequency: The frequency that was returned.
        :param kwargs: Additional parameters.
        
        :return: Index of this entry in the log.
        """
        entry = {
            "type": "tone",
            "index": len(self.entries),
            "timestamp": datetime.now().isoformat(),
            "params": {
                "moods": moods if isinstance(moods, list) else [moods],
                "intensity": intensity,
            },
            "result": {
                "frequency": result_frequency,
            },
        }
        entry["params"].update(kwargs)
        self.entries.append(entry)
        return entry["index"]
    
    def log_wave(
        self,
        wave_type: str,
        frequency: float,
        duration: float,
        **kwargs: Any,
    ) -> int:
        """
        Log a wave generation call.
        
        :param wave_type: Type of wave ("harmonic", "saw", "square", "sine").
        :param frequency: Frequency in Hz.
        :param duration: Duration in seconds.
        :param kwargs: Additional parameters (harmonic_dict, depth_level, etc.).
        
        :return: Index of this entry in the log.
        """
        entry = {
            "type": "wave",
            "index": len(self.entries),
            "timestamp": datetime.now().isoformat(),
            "params": {
                "wave_type": wave_type,
                "frequency": frequency,
                "duration": duration,
            },
        }
        entry["params"].update(kwargs)
        self.entries.append(entry)
        return entry["index"]
    
    def log_operation(
        self,
        operation: str,
        inputs: List[int],
        **kwargs: Any,
    ) -> int:
        """
        Log an operation combining multiple waves (e.g., append, add).
        
        :param operation: Operation name ("append", "add", "mix").
        :param inputs: List of entry indices that were combined.
        :param kwargs: Additional parameters.
        
        :return: Index of this entry in the log.
        """
        entry = {
            "type": "operation",
            "index": len(self.entries),
            "timestamp": datetime.now().isoformat(),
            "params": {
                "operation": operation,
                "input_indices": inputs,
            },
        }
        entry["params"].update(kwargs)
        self.entries.append(entry)
        return entry["index"]
    
    def log_output(
        self,
        filename: str,
        source_index: Optional[int] = None,
    ) -> int:
        """
        Log a file output.
        
        :param filename: Output filename.
        :param source_index: Index of the entry that was saved.
        
        :return: Index of this entry in the log.
        """
        entry = {
            "type": "output",
            "index": len(self.entries),
            "timestamp": datetime.now().isoformat(),
            "params": {
                "filename": filename,
                "source_index": source_index,
            },
        }
        self.entries.append(entry)
        return entry["index"]
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Return the full session as a dictionary.
        
        :return: Dictionary containing metadata and all entries.
        """
        return {
            "metadata": self.metadata,
            "entries": self.entries,
        }
    
    def save(self, filename: Optional[str] = None) -> str:
        """
        Save the session log to a JSON file.
        
        :param filename: Optional custom filename.
        
        :return: Path to the saved file.
        """
        if not path.exists(self.output_dir):
            makedirs(self.output_dir)
        
        if filename is None:
            filename = f"{self.session_name}.json"
        
        filepath = path.join(self.output_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)
        
        print(f"Session saved to: {filepath}")
        return filepath
    
    @classmethod
    def load(cls, filepath: str) -> "SessionLogger":
        """
        Load a session from a JSON file.
        
        :param filepath: Path to the session file.
        
        :return: SessionLogger instance with loaded data.
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        logger = cls(session_name=data["metadata"]["session_name"])
        logger.metadata = data["metadata"]
        logger.entries = data["entries"]
        
        return logger
    
    def print_summary(self) -> None:
        """
        Print a summary of the session.
        """
        print(f"\n=== Session: {self.session_name} ===")
        print(f"Root frequency: {self.metadata.get('root_frequency')} Hz")
        print(f"Sample rate: {self.metadata.get('sample_rate')} Hz")
        print(f"Total entries: {len(self.entries)}")
        
        # Count by type
        type_counts = {}
        for entry in self.entries:
            t = entry["type"]
            type_counts[t] = type_counts.get(t, 0) + 1
        
        for t, count in type_counts.items():
            print(f"  - {t}: {count}")
        print()
