from floodrisk.evaluation import alarm_tradeoff


def test_thresholds_are_frozen_before_test_scoring():
    validation_y = [0, 1, 0, 1]
    validation_p = [.8, .7, .4, .9]
    test_p = [.9, .8, .2, .1]
    first = alarm_tradeoff(validation_y, validation_p, [0, 1, 0, 1], test_p, .5)
    second = alarm_tradeoff(validation_y, validation_p, [1, 1, 0, 0], test_p, .5)
    assert [(row['policy'], row['threshold']) for row in first] == [
        (row['policy'], row['threshold']) for row in second]
    held_out = [row for row in first if row['policy'] == 'Current policy' and row['split'] == 'Held-out test'][0]
    assert held_out['detected_days'] == 1
    assert held_out['recall'] == .5
    assert held_out['false_alarms_per_100'] == 25
