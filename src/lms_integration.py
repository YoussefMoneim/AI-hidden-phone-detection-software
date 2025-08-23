"""
LMS Integration Module
Provides seamless integration with popular Learning Management Systems
"""

import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
import sys
import os

# Add project root to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

logger = logging.getLogger(__name__)

@dataclass
class ExamSession:
    """Exam session data from LMS"""
    id: str
    course_id: str
    course_name: str
    exam_name: str
    start_time: datetime
    end_time: datetime
    student_count: int
    proctor_id: str
    settings: Dict[str, Any]

@dataclass
class Student:
    """Student data from LMS"""
    id: str
    name: str
    email: str
    course_id: str
    enrollment_date: datetime

class LMSIntegration:
    """Base class for LMS integrations"""
    
    def __init__(self, lms_type: str, api_key: str, base_url: str):
        self.lms_type = lms_type
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
    
    async def get_active_exams(self) -> List[ExamSession]:
        """Get active exam sessions from LMS"""
        raise NotImplementedError
    
    async def get_students_for_exam(self, exam_id: str) -> List[Student]:
        """Get students enrolled in an exam"""
        raise NotImplementedError
    
    async def send_violation_alert(self, exam_id: str, student_id: str, violation_data: Dict) -> bool:
        """Send violation alert to LMS"""
        raise NotImplementedError
    
    async def update_exam_status(self, exam_id: str, status: str) -> bool:
        """Update exam status in LMS"""
        raise NotImplementedError

class CanvasIntegration(LMSIntegration):
    """Canvas LMS integration"""
    
    def __init__(self, api_key: str, base_url: str):
        super().__init__("canvas", api_key, base_url)
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}'
        })
    
    async def get_active_exams(self) -> List[ExamSession]:
        """Get active Canvas quizzes/exams"""
        try:
            # Get courses with active quizzes
            courses_response = self.session.get(f"{self.base_url}/api/v1/courses")
            courses_response.raise_for_status()
            courses = courses_response.json()
            
            active_exams = []
            for course in courses:
                # Get quizzes for each course
                quizzes_response = self.session.get(
                    f"{self.base_url}/api/v1/courses/{course['id']}/quizzes"
                )
                if quizzes_response.status_code == 200:
                    quizzes = quizzes_response.json()
                    
                    for quiz in quizzes:
                        # Check if quiz is currently active
                        if self._is_quiz_active(quiz):
                            exam_session = ExamSession(
                                id=f"canvas_{course['id']}_{quiz['id']}",
                                course_id=str(course['id']),
                                course_name=course['name'],
                                exam_name=quiz['title'],
                                start_time=datetime.fromisoformat(quiz.get('due_at', '').replace('Z', '+00:00')),
                                end_time=datetime.fromisoformat(quiz.get('lock_at', '').replace('Z', '+00:00')),
                                student_count=await self._get_enrolled_students_count(course['id']),
                                proctor_id=course.get('teacher_id', ''),
                                settings={
                                    'quiz_type': quiz.get('quiz_type', 'assignment'),
                                    'time_limit': quiz.get('time_limit'),
                                    'allowed_attempts': quiz.get('allowed_attempts', 1)
                                }
                            )
                            active_exams.append(exam_session)
            
            return active_exams
            
        except Exception as e:
            logger.error(f"Error getting active Canvas exams: {e}")
            return []
    
    async def get_students_for_exam(self, exam_id: str) -> List[Student]:
        """Get students enrolled in a Canvas course"""
        try:
            # Parse exam_id to get course_id
            course_id = exam_id.split('_')[1]
            
            students_response = self.session.get(
                f"{self.base_url}/api/v1/courses/{course_id}/users",
                params={'enrollment_type': 'student'}
            )
            students_response.raise_for_status()
            students_data = students_response.json()
            
            students = []
            for student_data in students_data:
                student = Student(
                    id=str(student_data['id']),
                    name=student_data['name'],
                    email=student_data['email'],
                    course_id=course_id,
                    enrollment_date=datetime.fromisoformat(
                        student_data.get('enrollment_date', '').replace('Z', '+00:00')
                    )
                )
                students.append(student)
            
            return students
            
        except Exception as e:
            logger.error(f"Error getting Canvas students: {e}")
            return []
    
    async def send_violation_alert(self, exam_id: str, student_id: str, violation_data: Dict) -> bool:
        """Send violation alert to Canvas"""
        try:
            # Create a comment in the quiz submission
            course_id = exam_id.split('_')[1]
            quiz_id = exam_id.split('_')[2]
            
            comment_data = {
                'comment': {
                    'text_comment': f"AI Detection Alert: {violation_data['device_type']} detected at {violation_data['timestamp']}. Risk level: {violation_data['risk_level']}"
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/courses/{course_id}/quizzes/{quiz_id}/submissions/{student_id}/comments",
                json=comment_data
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error sending Canvas violation alert: {e}")
            return False
    
    def _is_quiz_active(self, quiz: Dict) -> bool:
        """Check if quiz is currently active"""
        now = datetime.now()
        
        # Check if quiz has time restrictions
        if quiz.get('due_at'):
            due_time = datetime.fromisoformat(quiz['due_at'].replace('Z', '+00:00'))
            if now > due_time:
                return False
        
        if quiz.get('lock_at'):
            lock_time = datetime.fromisoformat(quiz['lock_at'].replace('Z', '+00:00'))
            if now > lock_time:
                return False
        
        return True
    
    async def _get_enrolled_students_count(self, course_id: str) -> int:
        """Get count of enrolled students"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/courses/{course_id}/users",
                params={'enrollment_type': 'student', 'per_page': 1}
            )
            if response.status_code == 200:
                # Get total count from headers
                return int(response.headers.get('Link', '0').split('page=')[-1].split('>')[0])
            return 0
        except:
            return 0

class BlackboardIntegration(LMSIntegration):
    """Blackboard LMS integration"""
    
    def __init__(self, api_key: str, base_url: str):
        super().__init__("blackboard", api_key, base_url)
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}'
        })
    
    async def get_active_exams(self) -> List[ExamSession]:
        """Get active Blackboard tests"""
        try:
            # Get courses
            courses_response = self.session.get(f"{self.base_url}/learn/api/public/v1/courses")
            courses_response.raise_for_status()
            courses = courses_response.json()
            
            active_exams = []
            for course in courses['results']:
                # Get tests for each course
                tests_response = self.session.get(
                    f"{self.base_url}/learn/api/public/v1/courses/{course['courseId']}/contents"
                )
                if tests_response.status_code == 200:
                    contents = tests_response.json()
                    
                    for content in contents['results']:
                        if content.get('contentHandler', {}).get('id') == 'resource/x-bb-assignment':
                            # Check if it's an active test
                            if self._is_test_active(content):
                                exam_session = ExamSession(
                                    id=f"blackboard_{course['courseId']}_{content['id']}",
                                    course_id=course['courseId'],
                                    course_name=course['name'],
                                    exam_name=content['title'],
                                    start_time=datetime.fromisoformat(content.get('availability', {}).get('available', '')),
                                    end_time=datetime.fromisoformat(content.get('availability', {}).get('allowGuests', '')),
                                    student_count=await self._get_enrolled_students_count(course['courseId']),
                                    proctor_id=course.get('instructorId', ''),
                                    settings={
                                        'test_type': 'assignment',
                                        'time_limit': content.get('timeLimit', 0),
                                        'attempts_allowed': content.get('attemptsAllowed', 1)
                                    }
                                )
                                active_exams.append(exam_session)
            
            return active_exams
            
        except Exception as e:
            logger.error(f"Error getting active Blackboard exams: {e}")
            return []
    
    async def get_students_for_exam(self, exam_id: str) -> List[Student]:
        """Get students enrolled in a Blackboard course"""
        try:
            course_id = exam_id.split('_')[1]
            
            students_response = self.session.get(
                f"{self.base_url}/learn/api/public/v1/courses/{course_id}/users",
                params={'role': 'Student'}
            )
            students_response.raise_for_status()
            students_data = students_response.json()
            
            students = []
            for student_data in students_data['results']:
                student = Student(
                    id=student_data['id'],
                    name=f"{student_data.get('name', {}).get('given', '')} {student_data.get('name', {}).get('family', '')}",
                    email=student_data.get('contact', {}).get('email', ''),
                    course_id=course_id,
                    enrollment_date=datetime.fromisoformat(student_data.get('created', ''))
                )
                students.append(student)
            
            return students
            
        except Exception as e:
            logger.error(f"Error getting Blackboard students: {e}")
            return []
    
    def _is_test_active(self, content: Dict) -> bool:
        """Check if test is currently active"""
        now = datetime.now()
        
        availability = content.get('availability', {})
        if availability.get('available'):
            available_time = datetime.fromisoformat(availability['available'])
            if now < available_time:
                return False
        
        if availability.get('allowGuests'):
            end_time = datetime.fromisoformat(availability['allowGuests'])
            if now > end_time:
                return False
        
        return True
    
    async def _get_enrolled_students_count(self, course_id: str) -> int:
        """Get count of enrolled students"""
        try:
            response = self.session.get(
                f"{self.base_url}/learn/api/public/v1/courses/{course_id}/users",
                params={'role': 'Student', 'limit': 1}
            )
            if response.status_code == 200:
                return response.json().get('paging', {}).get('count', 0)
            return 0
        except:
            return 0

class MoodleIntegration(LMSIntegration):
    """Moodle LMS integration"""
    
    def __init__(self, api_key: str, base_url: str):
        super().__init__("moodle", api_key, base_url)
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}'
        })
    
    async def get_active_exams(self) -> List[ExamSession]:
        """Get active Moodle quizzes"""
        try:
            # Get courses
            courses_response = self.session.get(f"{self.base_url}/webservice/rest/server.php", params={
                'wstoken': self.api_key,
                'wsfunction': 'core_course_get_enrolled_courses_by_timeline_classification',
                'moodlewsrestformat': 'json',
                'classification': 'inprogress'
            })
            courses_response.raise_for_status()
            courses = courses_response.json()
            
            active_exams = []
            for course in courses.get('courses', []):
                # Get quizzes for each course
                quizzes_response = self.session.get(f"{self.base_url}/webservice/rest/server.php", params={
                    'wstoken': self.api_key,
                    'wsfunction': 'mod_quiz_get_quizzes_by_courses',
                    'moodlewsrestformat': 'json',
                    'courseids[0]': course['id']
                })
                
                if quizzes_response.status_code == 200:
                    quizzes_data = quizzes_response.json()
                    
                    for quiz in quizzes_data.get('quizzes', []):
                        if self._is_quiz_active(quiz):
                            exam_session = ExamSession(
                                id=f"moodle_{course['id']}_{quiz['id']}",
                                course_id=str(course['id']),
                                course_name=course['fullname'],
                                exam_name=quiz['name'],
                                start_time=datetime.fromtimestamp(quiz.get('timeopen', 0)),
                                end_time=datetime.fromtimestamp(quiz.get('timeclose', 0)),
                                student_count=await self._get_enrolled_students_count(course['id']),
                                proctor_id='',  # Moodle doesn't always provide this
                                settings={
                                    'quiz_type': 'quiz',
                                    'time_limit': quiz.get('timelimit', 0),
                                    'attempts_allowed': quiz.get('attempts', 1)
                                }
                            )
                            active_exams.append(exam_session)
            
            return active_exams
            
        except Exception as e:
            logger.error(f"Error getting active Moodle exams: {e}")
            return []
    
    async def get_students_for_exam(self, exam_id: str) -> List[Student]:
        """Get students enrolled in a Moodle course"""
        try:
            course_id = exam_id.split('_')[1]
            
            students_response = self.session.get(f"{self.base_url}/webservice/rest/server.php", params={
                'wstoken': self.api_key,
                'wsfunction': 'core_enrol_get_enrolled_users',
                'moodlewsrestformat': 'json',
                'courseid': course_id
            })
            students_response.raise_for_status()
            students_data = students_response.json()
            
            students = []
            for student_data in students_data:
                if 'student' in [role['shortname'] for role in student_data.get('roles', [])]:
                    student = Student(
                        id=str(student_data['id']),
                        name=student_data['fullname'],
                        email=student_data['email'],
                        course_id=course_id,
                        enrollment_date=datetime.fromtimestamp(student_data.get('timecreated', 0))
                    )
                    students.append(student)
            
            return students
            
        except Exception as e:
            logger.error(f"Error getting Moodle students: {e}")
            return []
    
    def _is_quiz_active(self, quiz: Dict) -> bool:
        """Check if quiz is currently active"""
        now = datetime.now()
        
        if quiz.get('timeopen'):
            open_time = datetime.fromtimestamp(quiz['timeopen'])
            if now < open_time:
                return False
        
        if quiz.get('timeclose'):
            close_time = datetime.fromtimestamp(quiz['timeclose'])
            if now > close_time:
                return False
        
        return True
    
    async def _get_enrolled_students_count(self, course_id: str) -> int:
        """Get count of enrolled students"""
        try:
            response = self.session.get(f"{self.base_url}/webservice/rest/server.php", params={
                'wstoken': self.api_key,
                'wsfunction': 'core_enrol_get_enrolled_users',
                'moodlewsrestformat': 'json',
                'courseid': course_id
            })
            if response.status_code == 200:
                students = response.json()
                return len([s for s in students if 'student' in [r['shortname'] for r in s.get('roles', [])]])
            return 0
        except:
            return 0

class LMSManager:
    """Manager for multiple LMS integrations"""
    
    def __init__(self):
        self.integrations = {}
        self._load_integrations()
    
    def _load_integrations(self):
        """Load configured LMS integrations"""
        # Canvas integration
        if settings.CANVAS_API_KEY and settings.CANVAS_BASE_URL:
            self.integrations['canvas'] = CanvasIntegration(
                settings.CANVAS_API_KEY, 
                settings.CANVAS_BASE_URL
            )
        
        # Blackboard integration
        if settings.BLACKBOARD_API_KEY and settings.BLACKBOARD_BASE_URL:
            self.integrations['blackboard'] = BlackboardIntegration(
                settings.BLACKBOARD_API_KEY,
                settings.BLACKBOARD_BASE_URL
            )
        
        # Moodle integration
        if settings.MOODLE_API_KEY and settings.MOODLE_BASE_URL:
            self.integrations['moodle'] = MoodleIntegration(
                settings.MOODLE_API_KEY,
                settings.MOODLE_BASE_URL
            )
    
    async def get_all_active_exams(self) -> List[ExamSession]:
        """Get active exams from all integrated LMS systems"""
        all_exams = []
        
        for lms_type, integration in self.integrations.items():
            try:
                exams = await integration.get_active_exams()
                all_exams.extend(exams)
                logger.info(f"Found {len(exams)} active exams in {lms_type}")
            except Exception as e:
                logger.error(f"Error getting exams from {lms_type}: {e}")
        
        return all_exams
    
    async def get_students_for_exam(self, exam_id: str) -> List[Student]:
        """Get students for a specific exam"""
        lms_type = exam_id.split('_')[0]
        
        if lms_type in self.integrations:
            return await self.integrations[lms_type].get_students_for_exam(exam_id)
        
        return []
    
    async def send_violation_alert(self, exam_id: str, student_id: str, violation_data: Dict) -> bool:
        """Send violation alert to appropriate LMS"""
        lms_type = exam_id.split('_')[0]
        
        if lms_type in self.integrations:
            return await self.integrations[lms_type].send_violation_alert(
                exam_id, student_id, violation_data
            )
        
        return False

# Global LMS manager instance
lms_manager = LMSManager() 