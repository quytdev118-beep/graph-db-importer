import pandas as pd
import logging
from pathlib import Path
from numbers_parser import Document

logger = logging.getLogger(__name__)

class FileReader:
    """Simplified file reader supporting CSV, Excel, and Numbers formats."""
    
    def __init__(self, folder_path: str):
        self.path = Path(folder_path)

    def get_files(self) -> list[Path]:
        if not self.path.exists():
            raise FileNotFoundError(f"Source folder not found: {self.path}")
        
        valid_extensions = {'.csv', '.xlsx', '.numbers'}
        files = [f for f in self.path.iterdir() if f.suffix.lower() in valid_extensions]
        
        if not files:
            raise FileNotFoundError(f"No valid data files found in {self.path}")
        return files

    def read_to_dataframe(self, file_path: Path) -> pd.DataFrame:
        ext = file_path.suffix.lower()
        try:
            if ext == '.csv':
                df = pd.read_csv(file_path, encoding='latin1', engine='python', on_bad_lines='error')
            elif ext == '.xlsx':
                df = pd.read_excel(file_path)
            elif ext == '.numbers':
                data = Document(str(file_path)).sheets[0].tables[0].rows(values_only=True)
                df = pd.DataFrame(data[1:], columns=data[0]) if len(data) > 1 else pd.DataFrame()
            else:
                raise ValueError(f"Unsupported extension: {ext}")
            
            return self._clean_df(df)
        except Exception as e:
            logger.error(f"Failed to read {file_path.name}: {e}")
            raise

    def _clean_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names for processing."""
        if not df.empty:
            df.columns = df.columns.astype(str).str.strip().str.lower().str.replace(' ', '_')
        return df
