import unittest

from glyph_auto.progress import Progress, worker_progress


class JobProgressTests(unittest.TestCase):
    def test_insert_count_survives_worker_pipe_and_keeps_readable_log(self):
        sent = Progress('Inserted 12/24 captions', label='Adding to Resolve',
                        completed=12, total=24, detail='12 of 24 clips inserted')
        received = worker_progress(sent.to_worker_line())
        self.assertEqual(str(received), 'Inserted 12/24 captions')
        self.assertEqual(received.label, 'Adding to Resolve')
        self.assertEqual(received.detail, '12 of 24 clips inserted')
        self.assertEqual(received.fraction, 0.5)

    def test_unknown_and_out_of_range_counts(self):
        self.assertIsNone(Progress('Connecting').fraction)
        self.assertIsNone(Progress('File length unavailable', completed=0, total=0).fraction)
        self.assertEqual(Progress('Extra bytes', completed=11, total=10).fraction, 1.0)

    def test_existing_worker_logs_and_malformed_events_stay_text(self):
        for line in ('Existing log', 'GMA_PROGRESS not json',
                     'GMA_PROGRESS ["wire message","title",3,"bad",""]'):
            with self.subTest(line=line):
                self.assertIs(type(worker_progress(line)), str)
                self.assertEqual(worker_progress(line), line)
