from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """
    Profil étendu lié au modèle User de Django pour gérer les rôles
    et informations complémentaires des membres d'INTIC CONGO.
    """
    ROLE_CHOICES = [
        ('ADMIN', 'Administrateur (Superviseur)'),
        ('COORDINATEUR', 'Coordinateur de Projets'),
        ('FORMATEUR', 'Formateur / Encadreur'),
        ('COMMUNICATION', 'Chargé de Communication'),
        ('MEMBRE', 'Membre Adhérent'),
        ('ETUDIANT', 'Étudiant / Stagiaire'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(
        max_length=30, 
        choices=ROLE_CHOICES, 
        default='MEMBRE', 
        verbose_name='Rôle'
    )
    telephone = models.CharField(max_length=25, blank=True, null=True, verbose_name='Téléphone')
    departement = models.CharField(max_length=100, blank=True, null=True, verbose_name='Département / Pôle')
    bio = models.TextField(blank=True, null=True, verbose_name='Notes & Biographie')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Dernière mise à jour')

    class Meta:
        verbose_name = 'Profil Utilisateur'
        verbose_name_plural = 'Profils Utilisateurs'

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Crée ou met à jour automatiquement le profil lors de la sauvegarde d'un User."""
    if created:
        default_role = 'ADMIN' if (instance.is_superuser or instance.is_staff) else 'MEMBRE'
        UserProfile.objects.create(user=instance, role=default_role)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()
        else:
            default_role = 'ADMIN' if (instance.is_superuser or instance.is_staff) else 'MEMBRE'
            UserProfile.objects.create(user=instance, role=default_role)
