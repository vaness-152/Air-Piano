import pygame

pygame.mixer.init()

sound = pygame.mixer.Sound("piano_samples/C4.wav")
sound.play()

pygame.time.wait(3000)

pygame.quit()