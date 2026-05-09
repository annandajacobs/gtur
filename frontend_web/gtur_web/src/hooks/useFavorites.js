import { useContext } from 'react';
import AppContext from '../context/AppContext';

export const useFavorites = () => {
  const context = useContext(AppContext);
  if (!context) return { toggleFavorite: () => {}, isFavorite: () => false };

  return { 
    toggleFavorite: context.toggleFavorite, 
    isFavorite: context.isFavorite, 
    loading: context.isLoadingFavorites 
  };
};