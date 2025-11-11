"""
Database module for CountPy-Counter using SQLite
"""
import sqlite3
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import get_project_root, ensure_dir


class Database:
    def __init__(self, db_path=None):
        """
        Initialize database connection

        Args:
            db_path: path to database file, default to data/countpy.db
        """
        if db_path is None:
            data_dir = os.path.join(get_project_root(), 'data')
            ensure_dir(data_dir)
            db_path = os.path.join(data_dir, 'countpy.db')

        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()

    def _connect(self):
        """Create database connection"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def _create_tables(self):
        """Create necessary tables if not exist"""
        # Detection history table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS detection_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                source_type TEXT NOT NULL,
                source_path TEXT,
                person_count INTEGER NOT NULL,
                chair_count INTEGER NOT NULL,
                total_count INTEGER NOT NULL,
                confidence_threshold REAL NOT NULL,
                saved_image_path TEXT,
                notes TEXT
            )
        ''')

        # Detection details table (for storing individual detections)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS detection_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                history_id INTEGER NOT NULL,
                class_name TEXT NOT NULL,
                confidence REAL NOT NULL,
                bbox_x1 INTEGER,
                bbox_y1 INTEGER,
                bbox_x2 INTEGER,
                bbox_y2 INTEGER,
                FOREIGN KEY (history_id) REFERENCES detection_history(id) ON DELETE CASCADE
            )
        ''')

        self.conn.commit()

    def add_detection(self, source_type: str, person_count: int, chair_count: int,
                     confidence_threshold: float, source_path: str = None,
                     saved_image_path: str = None, detections: List[Dict] = None,
                     notes: str = None) -> int:
        """
        Add a detection record to database

        Args:
            source_type: 'image', 'camera', or 'batch'
            person_count: number of persons detected
            chair_count: number of chairs detected
            confidence_threshold: threshold used for detection
            source_path: path to source image/video
            saved_image_path: path to saved annotated image
            detections: list of individual detection details
            notes: optional notes

        Returns:
            ID of inserted record
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        total_count = person_count + chair_count

        self.cursor.execute('''
            INSERT INTO detection_history
            (timestamp, source_type, source_path, person_count, chair_count,
             total_count, confidence_threshold, saved_image_path, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (timestamp, source_type, source_path, person_count, chair_count,
              total_count, confidence_threshold, saved_image_path, notes))

        history_id = self.cursor.lastrowid

        # Add detection details if provided
        if detections:
            for det in detections:
                bbox = det.get('bbox', [None, None, None, None])
                self.cursor.execute('''
                    INSERT INTO detection_details
                    (history_id, class_name, confidence, bbox_x1, bbox_y1, bbox_x2, bbox_y2)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (history_id, det['class'], det['confidence'],
                      bbox[0], bbox[1], bbox[2], bbox[3]))

        self.conn.commit()
        return history_id

    def get_all_history(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """
        Get all detection history

        Args:
            limit: maximum number of records to return
            offset: offset for pagination

        Returns:
            list of detection history records
        """
        self.cursor.execute('''
            SELECT id, timestamp, source_type, source_path, person_count,
                   chair_count, total_count, confidence_threshold,
                   saved_image_path, notes
            FROM detection_history
            ORDER BY timestamp DESC
            LIMIT ? OFFSET ?
        ''', (limit, offset))

        rows = self.cursor.fetchall()
        results = []

        for row in rows:
            results.append({
                'id': row[0],
                'timestamp': row[1],
                'source_type': row[2],
                'source_path': row[3],
                'person_count': row[4],
                'chair_count': row[5],
                'total_count': row[6],
                'confidence_threshold': row[7],
                'saved_image_path': row[8],
                'notes': row[9]
            })

        return results

    def search_history(self, start_date: str = None, end_date: str = None,
                      source_type: str = None) -> List[Dict]:
        """
        Search detection history with filters

        Args:
            start_date: start date (YYYY-MM-DD)
            end_date: end date (YYYY-MM-DD)
            source_type: filter by source type

        Returns:
            list of matching records
        """
        query = '''
            SELECT id, timestamp, source_type, source_path, person_count,
                   chair_count, total_count, confidence_threshold,
                   saved_image_path, notes
            FROM detection_history
            WHERE 1=1
        '''
        params = []

        if start_date:
            query += ' AND date(timestamp) >= ?'
            params.append(start_date)

        if end_date:
            query += ' AND date(timestamp) <= ?'
            params.append(end_date)

        if source_type:
            query += ' AND source_type = ?'
            params.append(source_type)

        query += ' ORDER BY timestamp DESC'

        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        results = []

        for row in rows:
            results.append({
                'id': row[0],
                'timestamp': row[1],
                'source_type': row[2],
                'source_path': row[3],
                'person_count': row[4],
                'chair_count': row[5],
                'total_count': row[6],
                'confidence_threshold': row[7],
                'saved_image_path': row[8],
                'notes': row[9]
            })

        return results

    def get_detection_details(self, history_id: int) -> List[Dict]:
        """
        Get detailed detections for a history record

        Args:
            history_id: ID of history record

        Returns:
            list of detection details
        """
        self.cursor.execute('''
            SELECT class_name, confidence, bbox_x1, bbox_y1, bbox_x2, bbox_y2
            FROM detection_details
            WHERE history_id = ?
        ''', (history_id,))

        rows = self.cursor.fetchall()
        results = []

        for row in rows:
            results.append({
                'class': row[0],
                'confidence': row[1],
                'bbox': [row[2], row[3], row[4], row[5]]
            })

        return results

    def delete_history(self, history_id: int):
        """
        Delete a history record and its details

        Args:
            history_id: ID of record to delete
        """
        self.cursor.execute('DELETE FROM detection_history WHERE id = ?', (history_id,))
        self.conn.commit()

    def clear_all_history(self):
        """Clear all history records"""
        self.cursor.execute('DELETE FROM detection_history')
        self.cursor.execute('DELETE FROM detection_details')
        self.conn.commit()

    def get_statistics(self) -> Dict:
        """
        Get overall statistics

        Returns:
            dictionary with statistics
        """
        self.cursor.execute('''
            SELECT
                COUNT(*) as total_detections,
                SUM(person_count) as total_persons,
                SUM(chair_count) as total_chairs,
                AVG(person_count) as avg_persons,
                AVG(chair_count) as avg_chairs
            FROM detection_history
        ''')

        row = self.cursor.fetchone()
        return {
            'total_detections': row[0] or 0,
            'total_persons': row[1] or 0,
            'total_chairs': row[2] or 0,
            'avg_persons': round(row[3], 2) if row[3] else 0,
            'avg_chairs': round(row[4], 2) if row[4] else 0
        }

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close()
