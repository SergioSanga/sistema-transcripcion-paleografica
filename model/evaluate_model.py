import editdistance

def calculate_cer(reference, hypothesis):
    """
    Calcula el CER (Character Error Rate) entre la transcripción de referencia y la generada.
    """
    ref_len = len(reference)
    if ref_len == 0:
        return 0.0 if len(hypothesis) == 0 else 1.0
    distance = editdistance.eval(reference, hypothesis)
    cer = distance / ref_len
    return cer

def calculate_wer(reference, hypothesis):
    """
    Calcula el WER (Word Error Rate) entre la transcripción de referencia y la generada.
    """
    ref_words = reference.split()
    hyp_words = hypothesis.split()
    ref_len = len(ref_words)
    if ref_len == 0:
        return 0.0 if len(hyp_words) == 0 else 1.0
    distance = editdistance.eval(ref_words, hyp_words)
    wer = distance / ref_len
    return wer
